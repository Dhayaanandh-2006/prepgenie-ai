"""The study plan, the daily questions and the mock interview."""
import json
from datetime import date, timedelta

import pytest

import config
from ai import chat
from database import connect
from pipeline import interview
from pipeline.plan import LANGUAGES, make_plan
from routes import plan

START = date(2027, 1, 1)


@pytest.mark.parametrize("days", [1, 2, 3, 10, 30, 90, 365])
@pytest.mark.parametrize("hours", [1, 2, 4])
def test_plan_fits_every_length(days, hours):
    made = make_plan(START, START + timedelta(days=days), "java", hours, ("tcs", "TCS"))
    assert [d["date"] for d in made] == [(START + timedelta(days=n)).isoformat() for n in range(days)]
    keys = [t["key"] for d in made for t in d["tasks"]]
    assert len(set(keys)) == len(keys) and all(d["tasks"] for d in made)      # a tick must belong to one task
    if days >= 30:
        parts = [d["part"] for d in made]
        assert parts.index("Java basics") < parts.index("Data structures and algorithms") < parts.index("Databases, systems and networks") < parts.index("Company and interviews")


def test_plan_page(client):
    assert client.get("/plan").status_code == client.get("/daily").status_code == client.get("/interview").status_code == client.get("/ai-interview").status_code == 200
    assert client.get("/api/plan").json["plan"] is None and client.get("/api/today").json["tasks"] == []
    drive = (plan.today() + timedelta(days=20)).isoformat()
    good = {"drive": drive, "language": "python", "hours": 2, "company": "infosys"}
    for wrong in ({"drive": "x"}, {"drive": plan.today().isoformat()}, {"drive": "2090-01-01"}, {"language": "cobol"}, {"language": ["c"]}, {"hours": 9}, {"company": "nobody"}, {"company": {"a": 1}}):
        assert client.post("/api/plan", json=good | wrong).status_code == 400, wrong
    made = client.post("/api/plan", json=good).json
    assert made["left"] == 20 and len(made["plan"]) == 20
    key = made["plan"][0]["tasks"][1]["key"]
    client.post("/api/plan/task", json={"key": key, "done": True})
    assert client.get("/api/today").json["tasks"][1]["done"] is True
    again = client.post("/api/plan", json=good | {"hours": 1}).json            # a new plan keeps the ticks
    assert again["plan"][0]["tasks"][1]["done"] is True
    client.post("/api/plan/task", json={"key": key, "done": False})
    assert client.get("/api/today").json["tasks"][1]["done"] is False


def test_daily_questions_and_streak(client, monkeypatch):
    first = plan.today()
    for n in (0, 1, 3):                                                       # one day is missing
        monkeypatch.setattr(plan, "today", lambda n=n: first + timedelta(days=n))
        seen = client.get("/api/daily").json
        assert len({q["id"] for q in seen["questions"]}) == 10 and not seen["finished"] and "correct_index" not in json.dumps(seen)
        assert [q["id"] for q in client.get("/api/daily").json["questions"]] == [q["id"] for q in seen["questions"]]
        for q in seen["questions"]:
            assert client.post(f"/api/questions/{q['id']}/attempt", json={"correct": False}).status_code == 200
        seen = client.get("/api/daily").json
        assert seen["finished"] and all(q["last"] is not None for q in seen["questions"])
        assert (seen["streak"], seen["best"]) == {0: (1, 1), 1: (2, 2), 3: (1, 2)}[n]
        assert len(seen["days"]) == 14 and seen["days"][-1] == {"day": (first + timedelta(days=n)).isoformat(), "done": True}


def test_finished_daily_questions_are_ticked_in_the_plan(client):
    client.post("/api/plan", json={"drive": (plan.today() + timedelta(days=5)).isoformat(), "language": "c", "hours": 1})
    assert client.get("/api/today").json["tasks"][0]["done"] is False
    for q in client.get("/api/daily").json["questions"]:
        client.post(f"/api/questions/{q['id']}/attempt", json={"correct": True})
    client.get("/api/daily")
    assert client.get("/api/today").json["tasks"][0]["done"] is True


def test_general_test_is_free(client):
    other = client.application.test_client()
    other.post("/api/signup", json={"name": "Ann", "email": "ann@example.com", "password": "long enough"})
    test = other.post("/api/mocks", json={"company": "general"}).json
    assert [p["count"] for p in test["parts"]] == [10, 10, 10, 10] and len(test["questions"]) == 40


def test_interview_without_ai(client):
    run = client.post("/api/interviews", json={"kind": "hr"}).json
    assert len(run["questions"]) == 5 and "guide" not in json.dumps(run)
    link = f"/api/interviews/{run['id']}"
    short = client.post(link + "/answer", json={"place": 0, "answer": "I am a student."}).json["questions"][0]["feedback"]
    long = "I study computer science at college. My best skill is Python. For example, in my last project I built a website with a team of 3, and 200 students used it. " \
           "I learned to plan the work, to test early and to explain my code. I want to use this skill in your company and learn how large systems are built."
    after = client.post(link + "/answer", json={"place": 0, "answer": long}).json
    better = after["questions"][0]
    assert short["score"] <= 4 < better["feedback"]["score"] and better["feedback"]["by"] == "rules" and better["guide"] and better["answer"] == long
    assert "guide" not in after["questions"][1] and client.get("/api/interviews").json[0]["answered"] == 1
    for wrong in ({"place": 9, "answer": "x"}, {"place": 0, "answer": " "}, {"place": 0, "answer": 5}, {"place": 0, "answer": "x" * 5000}, {"place": "0", "answer": "x"}):
        assert client.post(link + "/answer", json=wrong).status_code == 400
    assert client.post("/api/interviews", json={"kind": "nobody"}).status_code == client.post("/api/interviews", json={"kind": ["hr"]}).status_code == 404
    other = client.application.test_client()
    other.post("/api/signup", json={"name": "Ann", "email": "ann@example.com", "password": "long enough"})
    assert other.get(link).status_code == other.post(link + "/answer", json={"place": 0, "answer": "x"}).status_code == 404
    assert other.post("/api/interviews", json={"kind": "tcs"}).status_code == 403 and client.post("/api/interviews", json={"kind": "tcs"}).status_code == 200


def test_interview_with_ai(client, monkeypatch):
    replies = ['```json\n{"score": 8, "good": ["Clear."], "better": ["Add a number."], "next": "Which tools?"}\n```', '{"score": 99, "good": [], "better": []}', "sorry", '{"score": "x"}']
    monkeypatch.setattr(config, "SMART_AI_KEY", "secret-key")
    monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: replies.pop(0))
    link = f"/api/interviews/{client.post('/api/interviews', json={'kind': 'technical'}).json['id']}/answer"
    text = "A stack is last in first out and a queue is first in first out."
    feedback = lambda: client.post(link, json={"place": 0, "answer": text}).json["questions"][0]["feedback"]
    assert feedback() == {"score": 8, "good": ["Clear."], "better": ["Add a number."], "next": "Which tools?", "say": "Thank you.", "by": "ai", "parts": None, "improved": ""}
    assert [feedback()["by"] for _ in range(3)] == ["rules"] * 3              # a bad reply never reaches the page


def test_spoken_interview(client, monkeypatch):
    asked = []
    def pretend(rules, text, quick):
        asked.append(rules)
        return '{"score": 7, "good": ["Clear."], "better": [], "next": "Why Python?", "say": "Your library project sounds useful."}'
    link = f"/api/interviews/{client.post('/api/interviews', json={'kind': 'hr'}).json['id']}/answer"
    text, speech = "I built a library website in Python together with two friends from my class.", {"seconds": 30, "fillers": 2}
    assert client.post(link, json={"place": 0, "answer": text, "follow": True}).status_code == 400                    # nothing was asked yet
    monkeypatch.setattr(chat, "whole_answer", pretend)
    first = client.post(link, json={"place": 0, "answer": text, "speech": speech}).json["questions"][0]
    assert first["speech"] == speech and first["feedback"]["say"].startswith("Your library") and "wrote the words down" in asked[0]
    both = client.post(link, json={"place": 0, "answer": text + " It is easy to read.", "follow": True, "speech": speech}).json["questions"][0]
    assert both["answer"] == text and both["more"]["question"] == "Why Python?" and "Why Python?" in asked[1] and text in asked[1]
    client.post(link, json={"place": 1, "answer": text})
    assert "wrote the words down" not in asked[2]
    for wrong in ("x", {}, {"seconds": -1, "fillers": 0}, {"seconds": 1, "fillers": "2"}):
        assert client.post(link, json={"place": 0, "answer": text, "speech": wrong}).status_code == 400, wrong


def test_ai_interview_is_its_own_section(client):
    for page in ("/", "/plan"):
        assert 'href="/ai-interview"' in client.get(page).text
    visitor = client.application.test_client()
    for text in (client.get("/").text, client.get("/ai-interview").text, visitor.get("/").text):
        assert "AI Genie HR" in text and "AI Genie Coach" in text
    assert visitor.get("/ai-interview").status_code == 302
    assert client.post("/api/interviews", json={"kind": "hr", "training": True}).json["title"] == "HR training"


def test_the_coach_does_not_tell_the_technical_answer(client):
    for q in client.post("/api/interviews", json={"kind": "technical"}).json["questions"]:
        guide = dict(interview.TECHNICAL)[q["question"]]
        assert len(q["coach"]) >= 3 and not any(line in guide or guide in line for line in q["coach"])


def test_a_good_technical_answer_scores_high():
    for question, guide in interview.TECHNICAL:
        assert interview.simple_check({"words": guide}, guide + " For example, I used this in 2 projects.")["score"] >= 7, question
