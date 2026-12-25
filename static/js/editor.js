// A small code editor with Run. Used on the Compiler page and in coding questions.
const LANGUAGE_NAMES = { c: "C", cpp: "C++", python: "Python", java: "Java" };
const STARTERS = {
  c: '#include <stdio.h>\n\nint main() {\n    int n;\n    scanf("%d", &n);\n    printf("%d\\n", n * 2);\n    return 0;\n}\n',
  cpp: '#include <iostream>\n#include <vector>\nusing namespace std;\n\nint main() {\n    int n;\n    cin >> n;\n    cout << n * 2 << "\\n";\n    return 0;\n}\n',
  python: 'name = input("Your name: ")\nprint("Hello", name)\n',
  java: 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner in = new Scanner(System.in);\n        String name = in.nextLine();\n        System.out.println("Hello " + name);\n    }\n}\n',
};

// python: the first text for Python. question: shows "Check my code". save: a name, to keep the code for next time.
// challenge: {id, sample, done(reply)} shows "Check all tests" and works in every language.
function codeEditor({ python, question, save, challenge } = {}) {
  const starters = { ...STARTERS, ...(python ? { python } : {}) };
  const memory = {};                                                        // the code of each language
  const kept = (language) => { try { return save && localStorage.getItem(`code:${save}:${language}`); } catch { return null; } };
  const language = el("select", { "aria-label": "Language" }, Object.entries(LANGUAGE_NAMES).map(([value, name]) => el("option", { value }, name)));
  const area = el("textarea", { className: "mono", spellcheck: false, autocapitalize: "off", autocomplete: "off", wrap: "off", "aria-label": "Your code. Press Escape, then Tab, to leave the editor." });
  const lines = el("div", { className: "line-numbers mono", "aria-hidden": "true" });
  const typed = el("textarea", { className: "mono", spellcheck: false, rows: 3, placeholder: "One value on each line", value: challenge?.sample ?? "" });
  const result = el("div", { className: "run-result", role: "status" });
  const run = el("button", { type: "button", title: "Ctrl + Enter" }, "▶ Run");
  const check = question || challenge ? el("button", { type: "button", className: challenge ? "" : "quiet" }, challenge ? "✓ Check all tests" : "Check my code") : null;
  const explain = typeof openHelper === "function" ? el("button", { type: "button", className: "quiet explain" }, "Explain my code") : null;
  const reset = el("button", { type: "button", className: "quiet" }, "Start again");
  let now = "python", leaving = false, bad = null, lastProblem = "";

  function draw() {
    const count = area.value.split("\n").length;
    lines.replaceChildren(...Array.from({ length: count }, (_, i) => el("div", { className: i + 1 === bad ? "bad-line" : "" }, String(i + 1))));
    area.rows = Math.min(24, Math.max(9, count + 1));
    lines.scrollTop = area.scrollTop;
  }
  function changed() {
    memory[now] = area.value;
    bad = null;
    try { if (save) localStorage.setItem(`code:${save}:${now}`, area.value); } catch { /* storage is full or off */ }
    draw();
  }
  function open(name) {
    now = name;
    area.value = memory[name] ?? kept(name) ?? starters[name];
    bad = null;
    if (question) check.hidden = name !== "python";
    language.value = name;
    draw();
  }
  // insertText keeps Ctrl+Z working
  function insert(text) { if (!document.execCommand("insertText", false, text)) { area.setRangeText(text, area.selectionStart, area.selectionEnd, "end"); changed(); } }

  function indent(back) {                                                   // Tab and Shift+Tab, also for many lines
    const from = area.value.lastIndexOf("\n", area.selectionStart - 1) + 1, to = area.selectionEnd;
    const block = area.value.slice(from, to);
    if (!back && !block.includes("\n")) return insert("    ");
    const moved = block.replace(/^/gm, back ? "" : "    ").replace(back ? /^ {1,4}/gm : /$^/, "");
    if (moved === block) return;
    area.setSelectionRange(from, to);
    insert(moved);
    area.setSelectionRange(moved.includes("\n") ? from : from + moved.length, from + moved.length);
  }
  area.addEventListener("keydown", (event) => {
    if (event.key === "Escape") { leaving = true; return; }                 // then Tab moves on as usual
    if (event.key === "Tab" && !leaving) { event.preventDefault(); indent(event.shiftKey); }
    else if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) { event.preventDefault(); if (!run.disabled) run.click(); }
    else if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      const line = area.value.slice(area.value.lastIndexOf("\n", area.selectionStart - 1) + 1, area.selectionStart);
      insert("\n" + line.match(/^ */)[0] + (/[:{]\s*$/.test(line) ? "    " : ""));
    } else if (event.key === "}" && /^ {4,}$/.test(area.value.slice(area.value.lastIndexOf("\n", area.selectionStart - 1) + 1, area.selectionStart))) {
      event.preventDefault();
      indent(true);
      insert("}");
    }
    if (event.key !== "Shift") leaving = false;
  });
  area.addEventListener("input", changed);
  area.addEventListener("scroll", () => { lines.scrollTop = area.scrollTop; }, { passive: true });
  language.onchange = () => {
    open(language.value);
    result.replaceChildren();
    try { localStorage.setItem("language", now); } catch { /* storage is off */ }
  };
  reset.onclick = () => {
    if (area.value !== starters[now] && !confirm("Delete this code and start again?")) return;
    area.value = starters[now];
    changed();
    result.replaceChildren();
  };

  function problem(reply) {
    lastProblem = [reply.error, reply.tip].filter(Boolean).join("\n");
    if (!reply.error) return [];
    bad = reply.line;
    draw();
    return [el("p", { className: "run-label bad-text" }, (reply.stage === "compile" ? "It did not compile" : "It stopped with an error") + (reply.line ? ` (line ${reply.line})` : "")),
      el("pre", { className: "bad-text" }, reply.error), reply.tip ? el("p", {}, el("strong", {}, "Tip: "), reply.tip) : null];
  }
  async function send(words, work) {
    run.disabled = true;
    if (check) check.disabled = true;
    bad = null;
    draw();
    result.replaceChildren(el("p", { className: "muted" }, words));
    try { result.replaceChildren(...(await work()).flat(Infinity).filter(Boolean)); }
    catch (error) { result.replaceChildren(el("p", { className: "bad-text" }, error.message)); }
    run.disabled = false;
    if (check) check.disabled = false;
  }
  run.onclick = () => send(now === "python" ? "Running…" : "Compiling and running…", async () => {
    const reply = await api("/run", { language: now, code: area.value, input: typed.value });
    return [reply.output || reply.ok ? [el("p", { className: "run-label" }, `Output · ${reply.seconds} s`), el("pre", {}, reply.output || "(nothing was printed)")] : null, problem(reply),
      reply.notes ? el("details", { open: true }, el("summary", {}, "The compiler warns you"), el("pre", {}, reply.notes)) : null,
      question && reply.ok && !reply.output ? el("p", { className: "muted" }, "A function prints nothing by itself. Press “Check my code”, or add a print() that calls it.") : null];
  });
  const box = (label, text) => el("div", {}, el("p", { className: "run-label" }, label), el("pre", {}, text || "(nothing)"));
  function testRow(test, i) {
    const name = `${test.ok ? "✓" : "✗"} ${test.hidden ? "Hidden test" : "Example"} ${i + 1}: ${test.ok ? "passed" : test.why}`;
    if (test.hidden) return el("li", { className: test.ok ? "passed" : "failed" }, name);
    return el("li", { className: test.ok ? "passed" : "failed" }, el("details", { open: !test.ok }, el("summary", {}, name),
      el("div", { className: "compare" }, box("Input", test.input), box("Should print", test.wanted), box("Your code printed", test.got)),
      test.error ? el("p", { className: "bad-text lines" }, test.error) : null, test.tip ? el("p", {}, el("strong", {}, "Tip: "), test.tip) : null));
  }
  if (challenge) check.onclick = () => send("Checking all tests…", async () => {
    const reply = await api(`/challenges/${challenge.id}/check`, { language: now, code: area.value });
    if (reply.stage === "compile") return problem(reply);
    const right = reply.tests.filter((t) => t.ok).length, wrong = reply.tests.find((t) => !t.ok);
    lastProblem = wrong ? (wrong.hidden ? `The examples are right, but a hidden test failed: ${wrong.why}.` : `Input:\n${wrong.input}\nShould print:\n${wrong.wanted}\nIt printed:\n${wrong.got}\n${wrong.error}`) : "";
    if (reply.ok) { const at = check.getBoundingClientRect(); Dots.pop(at.left + at.width / 2, at.top); }
    challenge.done?.(reply, right);
    return [el("p", { className: "verdict " + (reply.ok ? "good" : "bad") }, `${reply.ok ? "✓ All" : `✗ ${right} of`} ${reply.total} tests passed`),
      el("ol", { className: "tests" }, reply.tests.map(testRow)),
      reply.tests.length < reply.total ? el("p", { className: "muted" }, "A test took too long, so the other tests were not run.") : null,
      !reply.ok && wrong?.hidden && !reply.tests.some((t) => !t.hidden && !t.ok) ? el("p", { className: "muted" }, "The examples work. Think about special cases: one element, equal values, zero, the largest input.") : null];
  });
  else if (check) check.onclick = () => send("Checking…", async () => {
    const reply = await api(`/questions/${question}/check`, { code: area.value });
    const right = reply.checks.length > 0 && reply.ok && reply.checks.every((c) => c.ok);
    if (right) { const at = check.getBoundingClientRect(); Dots.pop(at.left + at.width / 2, at.top); }
    return [reply.checks.length ? table(["", "Input", "Should give", "Your code gave"], reply.checks.map((c) => [c.ok ? "✓" : "✗", c.input, c.output, c.got])) : null,
      right ? el("p", { className: "verdict good" }, "✓ Right for every example") : reply.ok ? el("p", { className: "verdict bad" }, "✗ Not right yet") : null, problem(reply)];
  });

  let first = "python";
  try { if (!question) first = localStorage.getItem("language") || (challenge ? "c" : "python"); } catch { /* storage is off */ }
  open(first in LANGUAGE_NAMES ? first : "python");
  const context = () => ({ code: area.value, language: LANGUAGE_NAMES[now], problem: lastProblem });
  if (explain) explain.onclick = () => openHelper({ question, challenge: challenge?.id, editor: context, title: "Your code", ask: ["Explain my code line by line.", "code"] });
  const node = el("div", { className: "editor" },
    el("div", { className: "editor-bar" }, language, run, check, explain, reset),
    el("div", { className: "editor-box" }, lines, area),
    el("details", {}, el("summary", {}, "Input for the program"), typed), result);
  if (!question) node.querySelector("details").open = true;
  return { node, context, submit: () => check?.click(), value: () => (area.value === starters[now] ? "" : area.value.trim()) };
}
