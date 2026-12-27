"""Speed maths, English practice, writing tasks and the speaking test."""
import json

from ai import chat, voice
from pipeline import english

MAIL = "Dear Mr. Rao,\n\nI need four days of leave from 10 to 13 May because my sister gets married. " + "I finished my tasks and Priya does my work in that time. " * 6 + "\n\nKind regards,\nMia"


def test_pages(client):
    for name in ("speed", "english", "writing", "speaking"):
        assert client.get("/tools/" + name).status_code == 200 and f"/tools/{name}" in client.get("/tools").text


def test_the_texts_fit_together():
    data = english.practice()
    for item in data["errors"]:
        assert 0 <= item["wrong"] <= len(item["parts"]) and item["why"] and bool(item["correct"]) == bool(item["wrong"]), item
        assert not item["wrong"] or item["parts"][item["wrong"] - 1] != item["correct"]
    assert all(len(set(order)) == 4 for order in data["orders"])
    assert all(len(set(q["options"])) == 4 and 0 <= q["correct"] < 4 for p in data["passages"] for q in p["questions"])
    assert len(data["errors"]) >= 20 and all(least < most for _, _, _, least, most, _ in english.WRITING.values())


def check(client, text, task="leave"):
    return client.post("/api/writing/check", json={"task": task, "text": text})


def test_writing_with_rules(client):
    good = check(client, MAIL).json
    bad = check(client, "i want leave for four days, i will recieve the mail tommorow and come").json
    assert good["by"] == "rules" and good["score"] == 7 and not good["better"] and not good["fixes"]
    assert bad["score"] < 4 and {"receive", "tomorrow", "I"} == {f["to"] for f in bad["fixes"]}
    assert check(client, "too short").status_code == check(client, "word " * 1000).status_code == check(client, 5).status_code == 400
    assert check(client, MAIL, "nothing").status_code == check(client, MAIL, ["leave"]).status_code == 404
    assert client.application.test_client().post("/api/writing/check", json={"task": "leave", "text": MAIL}).status_code == 401


def test_writing_with_ai(client, monkeypatch):
    reply = {"score": 8, "good": ["Polite."], "better": ["Name the days first."], "fixes": [{"from": "gets married", "to": "is getting married", "why": "A fixed plan."}, {"from": "not in the text", "to": "x", "why": "y"}]}
    monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: json.dumps(reply))
    found = check(client, MAIL).json
    assert found["by"] == "ai" and found["score"] == 8 and [f["from"] for f in found["fixes"]] == ["gets married"]
    short = check(client, "Dear Mr. Rao, my sister gets married and I need leave. Thanks, Mia").json
    assert short["score"] == 6 and "at least 70" in short["better"][0]
    for wrong in ("sorry", '{"score": 99, "good": [], "better": []}', '{"score": "8", "good": [], "better": []}', '{"score": 8, "good": 5, "better": []}', '{"score": 8, "good": [], "better": [], "fixes": ["x"]}'):
        monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: wrong)
        assert check(client, MAIL).json["by"] == "rules"


def test_listen_in_the_speaking_test(client, monkeypatch):
    sound = {"data": b"\0\0" * 16000, "content_type": "application/octet-stream"}
    assert client.post("/api/voice/listen", **sound).status_code == 503
    monkeypatch.setattr(voice, "ready", lambda: True)
    monkeypatch.setattr(voice, "listen", lambda data, topic: "hello")
    assert client.post("/api/voice/listen", **sound).json["text"] == "hello"
    assert client.post("/api/voice/listen", json={}).status_code == 415
