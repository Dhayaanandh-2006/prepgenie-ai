"""Runs the student's own C, C++, Python or Java program on this computer.

Each run gets a new empty folder and is stopped after a few seconds. It also has a limit on memory
and on printed text. This protects against mistakes such as endless loops. It is NOT a safe box for
code from strangers: the program can still open files, exactly as if you ran it in a terminal.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import config

LANGUAGES = {"c": "C", "cpp": "C++", "python": "Python", "java": "Java"}
RUN_SECONDS, COMPILE_SECONDS, TEST_SECONDS = 8, 60, 4
MOST_TEXT = 40_000
MEMORY = 768 * 1024 * 1024
COMPILER_MEMORY = 3 * 1024 * 1024 * 1024
_turns = threading.BoundedSemaphore(2)          # at most two programs at the same time

# Calls the student's function with each example and writes what came back.
CHECKER = '''
import ast, json, sys
sys.path.insert(0, sys.argv[1])
import main
name, examples = json.load(open(sys.argv[2], encoding="utf-8"))
found = [v for v in vars(main).values() if callable(v) and getattr(v, "__module__", "") == "main"]
function = getattr(main, name, None) or (found[-1] if found else None)
if function is None:
    sys.exit("Write a function first, for example: def " + name + "(...):")
results = []
for example in examples:
    got = function(*ast.literal_eval("[" + example["input"] + "]"))
    try:
        ok = got == ast.literal_eval(example["output"])
    except (ValueError, SyntaxError):
        ok = str(got) == example["output"]
    results.append({**example, "got": repr(got), "ok": bool(ok)})
    json.dump(results, open(sys.argv[3], "w", encoding="utf-8"))
'''


def run_code(language, code, typed=""):
    """Returns {"stage", "ok", "output", "error", "line", "tip", "seconds"}."""
    with _turns, tempfile.TemporaryDirectory(prefix="prepgenie-", ignore_cleanup_errors=True) as folder:
        command, file, notes = _prepare(folder, language, code)
        if not command:
            return notes
        return _finish(_start(command, folder, typed, RUN_SECONDS), folder, file) | {"notes": notes}


def run_tests(language, code, tests):
    """Compile once, then run every test: [{"input", "output"}]. Adds "tests": [{"ok", "got", ...}] to the result."""
    with _turns, tempfile.TemporaryDirectory(prefix="prepgenie-", ignore_cleanup_errors=True) as folder:
        command, file, notes = _prepare(folder, language, code)
        if not command:
            return notes | {"tests": []}
        done = []
        for test in tests:
            ran = _finish(_start(command, folder, test["input"], TEST_SECONDS), folder, file)
            done.append(ran | {"ok": ran["ok"] and same_text(ran["output"], test["output"])})
            if ran["seconds"] >= TEST_SECONDS:      # an endless loop would only waste time on the other tests
                break
        return _result("run", "", len(done) == len(tests) and all(t["ok"] for t in done)) | {"tests": done, "notes": notes}


def same_text(got, wanted):
    """Spaces at the end of a line and empty lines at the end do not matter."""
    clean = lambda text: [line.rstrip() for line in text.rstrip().split("\n")]
    return clean(got) == clean(wanted)


def check_function(code, solution, examples):
    """Try the student's Python function on the examples of a question."""
    name = function_name(solution) or "solve"
    with _turns, tempfile.TemporaryDirectory(prefix="prepgenie-", ignore_cleanup_errors=True) as folder:
        work = Path(folder)
        (work / "main.py").write_text(code, encoding="utf-8")
        (work / "check.py").write_text(CHECKER, encoding="utf-8")
        (work / "examples.json").write_text(json.dumps([name, examples]), encoding="utf-8")
        out = work / "results.json"
        result = _finish(_start([_python_exe(), "-I", "-X", "utf8", "check.py", folder, "examples.json", str(out)],
                                folder, "", RUN_SECONDS), folder, "main.py")
        try:
            result["checks"] = json.loads(out.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            result["checks"] = []
    return result


def function_name(solution):
    match = re.search(r"^def (\w+)", solution, re.M)
    return match and match[1]


def starter(solution):
    """The first line of the solution's function, so the student knows which values arrive."""
    match = re.search(r"^def \w+\(.*?\).*?:", solution, re.M)
    return f"{match[0]}\n    # Write your code here\n    pass\n" if match else ""


def _python_exe():
    return getattr(sys, "_base_executable", None) or sys.executable


def _prepare(folder, language, code):
    """Save and compile. Returns (command to run it, file name, compiler notes) or (None, file name, the problem)."""
    if language == "python":
        Path(folder, "main.py").write_text(code, encoding="utf-8")
        return [_python_exe(), "-I", "-u", "-X", "utf8", "main.py"], "main.py", ""
    return _java(folder, code) if language == "java" else _c(folder, code, language)


def c_compiler():
    """The command that compiles C. Zig is one small download that contains a full C and C++ compiler."""
    zig = Path(config.ZIG)
    if zig.is_file():
        return {"c": [str(zig), "cc"], "cpp": [str(zig), "c++"]}
    if shutil.which("gcc") and shutil.which("g++"):
        return {"c": [shutil.which("gcc")], "cpp": [shutil.which("g++")]}
    return None


def _c(folder, code, language):
    file, tools = "main." + language, c_compiler()
    if not tools:
        return None, file, _result("compile", "There is no C compiler on this computer. See “Compiler” in README.md for the one-line install.")
    Path(folder, file).write_text(code, encoding="utf-8")
    ran = _start([*tools[language], "-std=" + {"c": "gnu17", "cpp": "gnu++20"}[language], "-Wall", "-fno-sanitize=undefined",
                  "-fdiagnostics-color=never", file, "-o", "program.exe", *([] if os.name == "nt" else ["-lm"])],
                 folder, "", COMPILE_SECONDS, COMPILER_MEMORY)
    built = _finish(ran, folder, file)
    if not built["ok"]:
        if "Stopped after" in built["error"]:
            built["tip"] = "The first C or C++ program takes longer, because the compiler prepares itself. Press Run again."
        return None, file, built | {"stage": "compile", "output": ""}
    return [str(Path(folder, "program.exe"))], file, built["error"]


def _java(folder, code):
    compiler = _java_tool("javac")
    if not compiler:
        return None, "", _result("compile", "Java is not installed on this computer. Install a JDK from https://adoptium.net and restart the website.")
    plain = re.sub(r"/\*.*?\*/|//[^\n]*", "", code, flags=re.S)         # class names in comments do not count
    public = re.search(r"\bpublic\s+(?:(?:final|abstract)\s+)*(?:class|record|enum|interface)\s+(\w+)", plain)
    before_main = re.split(r"\bstatic\s+(?:final\s+)?void\s+main\b", plain)
    classes = re.findall(r"\b(?:class|record|enum|interface)\s+(\w+)", before_main[0])
    if len(before_main) < 2 or not classes:
        return None, "", _result("compile", "No main method was found.",
                                 tip="A Java program starts in a class with: public static void main(String[] args)")
    name = public[1] if public else classes[-1]
    package = re.search(r"^\s*package\s+([\w.]+)\s*;", plain, re.M)
    Path(folder, name + ".java").write_text(code, encoding="utf-8")
    built = _finish(_start([compiler, "-J-Xmx256m", "-encoding", "UTF-8", "-d", "out", name + ".java"], folder, "", COMPILE_SECONDS),
                    folder, name + ".java")
    if not built["ok"]:
        return None, "", built | {"stage": "compile", "error": built["error"] or built["output"], "output": ""}
    start = (package[1] + "." if package else "") + (name if name in classes else classes[-1])
    return [_java_tool("java"), "-Xmx256m", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-Dstdin.encoding=UTF-8", "-Dfile.encoding=UTF-8",
            "-cp", "out", start], name + ".java", ""


def _java_tool(name):
    """Prefer JAVA_HOME. The copy that Windows puts on PATH only starts the real one."""
    home = os.environ.get("JAVA_HOME")
    return (home and shutil.which(name, path=str(Path(home, "bin")))) or shutil.which(name)


def _start(command, folder, typed, seconds, memory=MEMORY):
    """Run a program and read what it prints. Returns (exit code, output, errors, why it was stopped, seconds)."""
    # The program must not see the keys from .env, so it only gets the settings it needs.
    keep = {k: v for k, v in os.environ.items() if k.upper() in ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "PATHEXT", "COMSPEC", "LANG", "HOME")}
    keep |= {"TEMP": folder, "TMP": folder, "TMPDIR": folder}
    if command[0] == config.ZIG:            # zig keeps its prepared libraries here, so only the first run is slow
        keep |= {"ZIG_GLOBAL_CACHE_DIR": config.ZIG_CACHE, "ZIG_LOCAL_CACHE_DIR": config.ZIG_CACHE}
    began = time.monotonic()
    extra = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
    program = subprocess.Popen(command, cwd=folder, env=keep, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, **extra)
    box = _Box(program, memory)
    stopped, texts = [], [bytearray(), bytearray()]

    def read(pipe, text):
        while part := pipe.read1(8192):
            if len(text) < MOST_TEXT:
                text += part[:MOST_TEXT - len(text)]
            elif not stopped:
                stopped.append("text")
                box.stop()

    def write():
        try:
            program.stdin.write(typed.encode("utf-8"))
            program.stdin.close()
        except OSError:                     # the program ended without reading its input
            pass

    threads = [threading.Thread(target=read, args=pair, daemon=True) for pair in ((program.stdout, texts[0]), (program.stderr, texts[1]))]
    threads.append(threading.Thread(target=write, daemon=True))
    for thread in threads:
        thread.start()
    try:
        program.wait(seconds)
    except subprocess.TimeoutExpired:
        stopped.append("time")
    box.stop()                              # also ends anything the program started itself
    program.wait()
    for thread in threads:
        thread.join(2)
    output, errors = (bytes(t).decode("utf-8", "replace").replace("\r\n", "\n") for t in texts)
    return program.returncode, output, errors, stopped[0] if stopped else "", time.monotonic() - began


def _finish(ran, folder, file):
    """Turn the raw result into something a student can read."""
    code, output, errors, stopped, seconds = ran
    for path in {folder, os.path.realpath(folder)}:
        errors = errors.replace(path + os.sep, "").replace(path, "")
    tip = ""
    if stopped == "time":
        errors += f"\nStopped after {seconds:.0f} seconds."
        tip = "Is there a loop that never ends? Check that its condition becomes false."
    elif stopped == "text":
        errors += "\nStopped: the program printed too much text."
        tip = "Is there a print inside a loop that never ends?"
    else:
        crash = CRASHES.get(code & 0xFFFFFFFF) if file.startswith("main.c") else None
        if crash:                           # a C program ends silently when it crashes
            errors += "\n" + crash[0]
        tip = crash[1] if crash else next((words for sign, words in TIPS if re.search(sign, errors)), "")
    lines = re.findall(re.escape(file) + r'(?:", line |:)(\d+)' + (r"(?=:\d+: (?:fatal )?error)" if file.startswith("main.c") else ""), errors)
    line = int(lines[-1 if file.endswith(".py") else 0]) if lines else None
    # C programs often end main() with another number than 0. That is not a crash.
    good = not stopped and (code == 0 or (file.startswith("main.c") and bool(output) and not errors.strip()))
    return _result("run", errors.strip(), good, output, line, tip, seconds)


def _result(stage, error, ok=False, output="", line=None, tip="", seconds=0.0):
    return {"stage": stage, "ok": ok, "output": output, "error": error, "line": line, "tip": tip, "seconds": round(seconds, 2)}


_MEMORY_TIP = "Often this is an array position outside the array, a pointer that was never set, or a missing & in scanf."
CRASHES = {0xC0000005: ("The program crashed: it used memory that does not belong to it.", _MEMORY_TIP),
           139: ("The program crashed: it used memory that does not belong to it.", _MEMORY_TIP),
           0xC0000374: ("The program crashed: it damaged its own memory.", "Something was written past the end of a malloc block, or freed twice."),
           0xC00000FD: ("The program crashed: the stack is full.", "A function keeps calling itself, or a local array is too big."),
           0xC0000094: ("The program crashed: a number was divided by zero.", "Check the value before you divide."),
           136: ("The program crashed: a number was divided by zero.", "Check the value before you divide.")}
TIPS = [
    (r"undeclared|undefined symbol|not declared", "A name is used before it exists. Check the spelling, the capital letters and the #include at the top."),
    (r"expected '?;'?|expected ';'", "A semicolon is missing, usually at the end of the line above."),
    (r"expected '?[)}\]]|expected expression", "Look at this line and the one above it for a missing bracket or semicolon."),
    (r"EOFError|NoSuchElementException", "The program asked for input. Type it in the Input box, one value on each line, and run again."),
    (r"IndentationError|TabError", "Check the spaces at the start of the line. Lines in the same block need the same number of spaces."),
    (r"SyntaxError", "Look at this line and the one above it for a missing bracket, quote or colon."),
    (r"NameError|cannot find symbol", "A name is used before it exists. Check the spelling and the capital letters. In Java, also check the import."),
    (r"ZeroDivisionError|/ by zero", "Something is divided by zero. Check the value before you divide."),
    (r"IndexError|IndexOutOfBounds", "The position is outside the list. The last position is the length minus 1."),
    (r"KeyError", "This key is not in the dictionary. Use .get() or check with “in” first."),
    (r"NullPointerException", "A variable is null, so it has no object yet. Create the object first."),
    (r"RecursionError|StackOverflowError", "The function keeps calling itself. Check that it has a case where it stops."),
    (r"MemoryError|OutOfMemoryError", "The program needs too much memory. Is a list growing without end?"),
    (r"ModuleNotFoundError", "Only the modules that come with Python work here."),
    (r"NumberFormatException|InputMismatchException|invalid literal for int", "A text was read where a number was expected. Check the Input box."),
    (r"incompatible types", "The value has a different type than the variable. Change the type or convert the value."),
    (r"should be declared in a file named", "Use only one public class."),
    (r"';' expected", "A semicolon is missing at the end of this line."),
    (r"TypeError", "The value has a type that does not fit here, for example a text and a number together."),
]


class _Box:
    """Holds a program and everything it starts, so all of it can be stopped together."""

    def __init__(self, program, memory):
        self.program, self.job = program, None
        if os.name != "nt":
            return
        import ctypes
        from ctypes import wintypes as w

        class Basic(ctypes.Structure):
            _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", w.DWORD), ("low", ctypes.c_size_t), ("high", ctypes.c_size_t),
                        ("processes", w.DWORD), ("affinity", ctypes.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD)]

        class Limits(ctypes.Structure):
            _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("one", ctypes.c_size_t), ("all", ctypes.c_size_t),
                        ("peak_one", ctypes.c_size_t), ("peak_all", ctypes.c_size_t)]

        self.api = ctypes.WinDLL("kernel32", use_last_error=True)
        self.api.CreateJobObjectW.restype = w.HANDLE
        self.api.CreateJobObjectW.argtypes = [w.LPVOID, w.LPCWSTR]
        self.api.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD]
        self.api.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
        self.api.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
        self.api.CloseHandle.argtypes = [w.HANDLE]
        limits = Limits()
        limits.basic.flags = 0x2000 | 0x200 | 0x8         # end with the job, total memory, number of processes
        limits.basic.processes, limits.all = 32, memory
        self.job = self.api.CreateJobObjectW(None, None)
        self.api.SetInformationJobObject(self.job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
        self.inside = self.api.AssignProcessToJobObject(self.job, int(program._handle))

    def stop(self):
        if self.job and self.inside:
            self.api.TerminateJobObject(self.job, 1)
        elif os.name != "nt":
            try:
                os.killpg(self.program.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            self.program.kill()

    def __del__(self):
        if self.job:
            self.api.CloseHandle(self.job)
