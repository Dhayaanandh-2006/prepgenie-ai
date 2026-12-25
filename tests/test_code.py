"""The compiler: Python and Java programs, limits, and who may start one."""
import json
import shutil
import time

import pytest

from database import connect
from pipeline import run_code as runner
from pipeline.bank_code import MORE_PROBLEMS
from pipeline.bank_text import PROBLEMS

needs_java = pytest.mark.skipif(not shutil.which("javac"), reason="Java is not installed")
HELLO = 'import java.util.*;\npublic class Hello {\n  public static void main(String[] a) {\n    int n = new Scanner(System.in).nextInt();\n    System.out.println("é " + n * 2);\n  }\n}'


def run(client, language, code, typed="", **more):
    return client.post("/api/run", json={"language": language, "code": code, "input": typed}, **more)


def test_python(client):
    good = run(client, "python", "a = int(input())\nprint('é', a * 2)", "21\n").json
    assert good["ok"] and good["output"] == "é 42\n" and not good["error"]
    bad = run(client, "python", "x = 1\nprint(y)").json
    assert not bad["ok"] and bad["line"] == 2 and "NameError" in bad["error"] and bad["tip"] and "prepgenie-" not in bad["error"]
    assert "Input box" in run(client, "python", "input()").json["tip"]


@needs_java
def test_java(client):
    assert run(client, "java", HELLO, "21").json["output"] == "é 42\n"
    bad = run(client, "java", HELLO.replace("* 2);", "* 2)")).json
    assert bad["stage"] == "compile" and bad["line"] == 5 and "semicolon" in bad["tip"]
    crash = run(client, "java", HELLO.replace("n * 2", "n / 0"), "1").json
    assert crash["stage"] == "run" and crash["line"] == 5 and "zero" in crash["tip"]
    two = "class A { int x = 3; }\nclass B { public static void main(String[] a) { System.out.print(new A().x); } }"
    assert run(client, "java", two).json["output"] == "3"
    assert "main" in run(client, "java", "class A {}").json["tip"]


def test_limits(monkeypatch):
    monkeypatch.setattr(runner, "RUN_SECONDS", 2)
    began = time.monotonic()
    assert "Stopped after" in runner.run_code("python", "while True: pass")["error"]
    loud = runner.run_code("python", "while True: print('x' * 1000)")
    assert "too much" in loud["error"] and len(loud["output"]) <= runner.MOST_TEXT
    assert not runner.run_code("python", "x = bytearray(2_000_000_000)")["ok"]
    child = "import subprocess, sys\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\nprint('done')"
    assert runner.run_code("python", child)["output"] == "done\n"
    assert time.monotonic() - began < 20


def test_program_cannot_see_the_keys(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret-key")
    assert "secret-key" not in runner.run_code("python", "import os; print(dict(os.environ))")["output"]


def test_other_websites_cannot_run_code(client):
    assert run(client, "python", "print(1)", headers={"Origin": "http://evil.example"}).status_code == 403
    client.post("/api/login", json={"email": "test@example.com", "password": "long enough"}, headers={"Host": "evil.example"})     # logged in, and still refused
    assert run(client, "python", "print(1)", headers={"Host": "evil.example"}).status_code == 403
    assert client.post("/api/run", data='{"language":"python","code":"print(1)"}', content_type="text/plain").status_code == 415
    assert run(client, "python", "print(1)", headers={"Origin": "http://localhost"}).status_code == 200
    assert run(client, "ruby", "1").status_code == 400 and run(client, "python", " ").status_code == 400


def test_built_in_solutions_pass_the_check():
    for _, problems in (PROBLEMS + MORE_PROBLEMS)[::6]:
        p = problems[0]
        result = runner.check_function(p["solution"], p["solution"], p["examples"])
        assert result["ok"] and len(result["checks"]) == len(p["examples"]) and all(c["ok"] for c in result["checks"]), p["question"]
        assert runner.starter(p["solution"]).startswith("def ")


def test_check_a_question(client):
    p = PROBLEMS[1][1][0]
    with connect() as db:
        db.execute("INSERT INTO topics (id, name, key, explanation, formulas, key_points) VALUES (1, 'T', 't', '', '[]', '[]')")
        db.execute("INSERT INTO questions (id, topic_id, section, difficulty, question, data) VALUES (1, 1, 'coding', 'easy', ?, ?)", (p["question"], json.dumps(p)))
    shown = client.get("/api/topics/1").json["questions"][0]
    assert shown["starter"].startswith("def search(nums, target):") and "answer" not in shown
    wrong = client.post("/api/questions/1/check", json={"code": "def mine(nums, target):\n    return 2"}).json
    assert [c["ok"] for c in wrong["checks"]] == [True, False]
    assert "function" in client.post("/api/questions/1/check", json={"code": "x = 1"}).json["error"]
    assert client.get("/code").status_code == 200
