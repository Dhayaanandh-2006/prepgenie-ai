"""Coding questions with test cases, C and C++, the study helper and the company sets."""
import pytest

import config
from database import connect
from ai import chat
from ai.explain_code import explain_code
from pipeline import run_code as runner
from pipeline.companies import COMPANIES, company_questions
from routes.challenges import CHALLENGES

needs_c = pytest.mark.skipif(not runner.c_compiler(), reason="There is no C compiler")
C = "#include <stdio.h>\nint main(void) {\n%s\n}"


@pytest.fixture(autouse=True)
def no_ollama(monkeypatch):
    monkeypatch.setattr(chat, "ollama_ready", lambda: False)


def run(client, language, code, typed=""):
    return client.post("/api/run", json={"language": language, "code": code, "input": typed}).json


@needs_c
def test_c(client):
    assert run(client, "c", C % 'int a, b; scanf("%d %d", &a, &b); printf("é %d", a + b);', "3 4")["output"] == "é 7"
    bad = run(client, "c", C % 'int a = 1\nprintf("%d", a);')
    assert bad["stage"] == "compile" and bad["ok"] is False and bad["line"] == 3 and "semicolon" in bad["tip"]
    crash = run(client, "c", C % "int *p = NULL;\n*p = 1;")
    assert crash["ok"] is False and "crashed" in crash["error"]
    assert "scanf" in run(client, "c", C % 'int a;\nscanf("%d", a);')["notes"]


@needs_c
def test_cpp(client):
    code = "#include <iostream>\n#include <vector>\nusing namespace std;\nint main() { vector<int> v{1, 2}; for (int i : v) cout << i; }"
    assert run(client, "cpp", code)["output"] == "12"


def test_every_challenge_is_complete():
    assert len(CHALLENGES) == 82
    for c in CHALLENGES.values():
        assert c["samples"] and len(c["hidden"]) >= 3 and c["hints"] and c["minutes"] > 0 and c["level"] in ("easy", "medium", "hard"), c["id"]


@pytest.mark.parametrize("language", ["python", pytest.param("c", marks=needs_c)])
def test_solutions_pass(language):
    for c in list(CHALLENGES.values())[::6]:
        assert runner.run_tests(language, c[language], c["samples"] + c["hidden"])["ok"], c["id"]


def test_check_a_challenge(client):
    name = next(iter(CHALLENGES))
    shown = client.get(f"/api/challenges/{name}").json
    assert not {"hidden", "python", "c"} & set(shown) and shown["hidden_count"] == len(CHALLENGES[name]["hidden"])
    check = lambda code: client.post(f"/api/challenges/{name}/check", json={"language": "python", "code": code})
    good = check(CHALLENGES[name]["python"]).json
    assert good["ok"] and len(good["tests"]) == good["total"]
    bad = check("print('no')").json
    assert not bad["ok"] and "wanted" in bad["tests"][0]
    assert not {"input", "wanted", "got"} & set(bad["tests"][-1])           # hidden tests stay hidden
    slow = check("while True: pass").json
    assert len(slow["tests"]) == 1 and slow["tests"][0]["why"] == "too slow"
    assert client.get("/api/challenges/nothing").status_code == 404
    client.post("/api/login", json={"email": "test@example.com", "password": "long enough"}, headers={"Host": "evil.example"})     # logged in, and still refused
    assert client.post(f"/api/challenges/{name}/check", json={"language": "python", "code": "1"}, headers={"Host": "evil.example"}).status_code == 403


def test_helper_without_ai(client):
    name = next(iter(CHALLENGES))
    ask = lambda **more: client.post("/api/chat", json={"messages": [{"role": "user", "content": "help"}], **more})
    assert client.get("/api/chat").json == {"ai": False, "model": config.CHAT_MODEL, "smart": False}
    assert CHALLENGES[name]["hints"][0] in ask(challenge=name, kind="hint").text
    assert "Line 1" in ask(code="x = 5", language="python", kind="code").text
    assert client.post("/api/chat", json={"messages": []}).status_code == 400
    assert "n, k" in explain_code("n, k = map(int, input().split())")


def test_helper_with_ai(client, monkeypatch):
    sent = {}

    class Reply:
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def raise_for_status(self): pass
        def iter_lines(self): return [b'{"message": {"content": "Step "}}', b'{"message": {"content": "1"}}']

    monkeypatch.setattr(chat, "ollama_ready", lambda: True)
    monkeypatch.setattr(chat, "ollama_loaded", lambda: False)
    ask = lambda **more: client.post("/api/chat", json={"messages": [{"role": "user", "content": "help"}], "challenge": next(iter(CHALLENGES)), **more}).text
    assert "AI is starting" in ask() and "Step by step" in ask()
    monkeypatch.setattr(chat, "ollama_loaded", lambda: True)
    assert ask(kind="hint").startswith("Hints")
    monkeypatch.setattr(chat.requests, "post", lambda url, json, **_: sent.update(json) or Reply())
    name = next(iter(CHALLENGES))
    assert client.post("/api/chat", json={"messages": [{"role": "user", "content": "Why?"}], "challenge": name}).text == "Step 1"
    assert CHALLENGES[name]["title"] in sent["messages"][0]["content"] and sent["messages"][-1]["content"] == "Why?"
    # A question about anything waits for the model, and an old long chat is shortened from the front.
    waits = iter([False, False, True])
    monkeypatch.setattr(chat, "ollama_loaded", lambda: next(waits))
    monkeypatch.setattr(chat.time, "sleep", lambda _: None)
    talk = [{"role": role, "content": f"{n} " + "x" * 2500} for n in range(5) for role in ("user", "assistant")] + [{"role": "user", "content": "Hi"}]
    assert client.post("/api/chat", json={"messages": talk}).text == "Step 1"
    assert sent["think"] is False and sent["messages"][-1]["content"] == "Hi" and 2 < len(sent["messages"]) < 6 and sent["messages"][1]["role"] == "user"
    monkeypatch.setattr(chat, "ollama_loaded", lambda: False)
    monkeypatch.setattr(chat, "LONGEST_START", -1)
    assert "still starting" in client.post("/api/chat", json={"messages": [{"role": "user", "content": "Hi"}]}).text


def test_genie_is_on_the_pages(client):
    page = client.get("/").text
    assert 'id="genie"' in page and "data-name=" in page and "js/chat.js" in page
    assert 'id="genie"' not in client.get("/mock").text               # no helper in a mock test


@pytest.mark.parametrize("name,size", [("soliton", 305), ("zoho", 162), ("amazon", 165), ("tcs", 166), ("microsoft", 165), ("infosys", 161), ("wipro", 163), ("accenture", 166), ("cognizant", 162), ("capgemini", 167)])
def test_company_set(client, name, size):
    page = client.get("/companies/" + name)
    assert page.status_code == 200 and f"{size}</p><h3>Questions with solutions" in page.text and "data-ids=" in page.text
    first = client.post("/api/companies/" + name, json={}).json
    assert first["saved"] == size and client.post("/api/companies/" + name, json={}).json["saved"] == 0
    with connect() as db:
        db.execute("UPDATE topics SET formulas = '[]' WHERE id = ?", (first["topic_id"],))
    client.post("/api/companies/" + name, json={})                 # an older set gets the new formulas
    topic = client.get(f"/api/topics/{first['topic_id']}").json
    assert topic["questions"] and all(f["formula"] and f["meaning"] for f in topic["formulas"])


def test_company_pages(client):
    assert client.get("/soliton").location == "/companies/soliton" and client.get("/companies").status_code == 200
    assert client.get("/companies/nobody").status_code == 404 and client.post("/api/companies/nobody", json={}).status_code == 404
    listed = [c for company in COMPANIES.values() for c in company["challenges"]]
    assert sorted(listed) == sorted(CHALLENGES)                    # every coding question belongs to exactly one company


def test_coding_page_names_no_company(client):
    shown = (client.get("/code").text + client.get("/api/challenges").text + str(list(CHALLENGES.values()))).lower()
    assert not [c["name"] for c in COMPANIES.values() if c["name"].lower() in shown]


def test_each_company_has_its_own_list(client):
    for number, company in enumerate(COMPANIES.values(), 1):
        page = client.get(f"/code?list={number}").text
        assert f'data-list="{number}" data-ids="{" ".join(company["challenges"])}"' in page and company["name"].lower() not in page.lower()
    for wrong in ("0", "99", "-1", "x"):
        assert 'data-list="" data-ids=""' in client.get("/code?list=" + wrong).text


def test_output_answers():
    for name in COMPANIES:
        for q in [q for q in company_questions(name) if q["section"] == "output"][::5]:
            if q["language"] == "Python" or runner.c_compiler():
                assert runner.same_text(runner.run_code(q["language"].lower().replace("++", "pp"), q["code"])["output"], q["answer"]), q["code"]


def test_smart_ai_and_what_happens_without_it(client, monkeypatch):
    sent = {}

    class Reply:
        lines = [b'data: {"choices": [{"delta": {"content": "Big "}}]}', b"", b'data: {"choices": [{"delta": {"content": "answer"}}]}', b'data: {"choices": []}', b"data: [DONE]"]
        wrong = None
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def raise_for_status(self):
            if self.wrong: raise self.wrong
        def iter_lines(self): return self.lines

    monkeypatch.setattr(config, "SMART_AI_KEY", "secret-key")
    monkeypatch.setattr(config, "SMART_AI_MODELS", ["one", "two"])
    monkeypatch.setattr(chat, "_busy_until", {})
    monkeypatch.setattr(chat, "ollama_ready", lambda: False)
    monkeypatch.setattr(chat.requests, "post", lambda url, json, headers, **_: sent.update(json, url=url, headers=headers) or Reply())
    status = client.get("/api/chat")
    assert status.json["smart"] and status.json["ai"] and "secret-key" not in status.text
    name = next(iter(CHALLENGES))
    ask = lambda **more: client.post("/api/chat", json={"messages": [{"role": "user", "content": "Why?"}], "challenge": name, **more}).text
    assert ask() == "Big answer" and sent["model"] == "one" and sent["url"].endswith("/chat/completions")
    assert CHALLENGES[name]["title"] in sent["messages"][0]["content"] and sent["headers"]["Authorization"] == "Bearer secret-key"
    assert ask(kind="hint").startswith("Hints")
    monkeypatch.setattr(Reply, "wrong", chat.requests.HTTPError("429 secret-key"))            # the free limit is reached
    assert "Step by step" in ask() and "secret-key" not in ask()
    chat._busy_until.clear()
    busy = Reply()
    busy.wrong = chat.requests.HTTPError("503")
    monkeypatch.setattr(Reply, "wrong", None)
    monkeypatch.setattr(chat.requests, "post", lambda url, json, headers, **_: busy if json["model"] == "one" else Reply())       # the first model is busy
    assert ask() == "Big answer" and list(chat._busy_until) == ["one"]                       # and it is not asked again for some minutes


def test_genie_knows_the_solved_questions():
    from ai.examples import solved_examples
    say = lambda *texts: [{"role": "user", "content": t} for t in texts]
    assert "endless ladder" in solved_examples(say("How do I solve an endless resistor ladder?"))
    assert "R = m(g + a)" in solved_examples(say("A person stands on a scale in a lift going up, what does the scale show?"))
    assert "endless ladder" in solved_examples(say("Explain the endless ladder", "another one"))
    assert solved_examples(say("Ask me 3 Soliton questions")).count("uestion: ") == 4
    assert solved_examples(say("hi")) == solved_examples(say("What is the capital of France?")) == ""
