"""The AI interview: subjects, the full interview, weak answers and the better version of an answer."""
import json

from ai import chat
from pipeline import interview
from pipeline.interview_questions import CLOSING, NAMES, SUBJECTS


def start(client, **wishes):
    return client.post("/api/interviews", json={"kind": "hr"} | wishes)


def asked(client, **wishes):
    return [q["question"] for q in start(client, **wishes).json["questions"]]


def test_the_questions_are_complete():
    rows = [q for q, _ in interview.TECHNICAL + interview.TECHNICAL_HARD] + [q[0] for q in interview.HR + interview.HR_HARD]
    assert len(set(rows)) == len(rows)
    assert set(SUBJECTS) == set(NAMES) and all(len(row) == 2 and all(row) for subject in SUBJECTS.values() for row in subject)
    for subject in ("python", "java", "c", "web", "electronics"):
        assert len(SUBJECTS[subject]) == 10


def test_every_subject_and_length(client):
    for subject in NAMES:
        for level in ("easy", "strict"):
            for count in interview.COUNTS:
                title, questions = interview.choose("technical", level, count, subject)
                names = {q["question"] for q in questions}
                assert len(names) == len(questions) == count and NAMES[subject] in title
                assert all(interview._SUBJECT_OF[q] == subject for q in names)
    for wrong in ("cooking", 5, ["dsa"], None):
        assert start(client, kind="technical", subject=wrong).status_code == 400


def test_full_interview(client):
    for count in interview.COUNTS:
        questions = start(client, kind="full", count=count, subject="python").json["questions"]
        styles = [q["style"] for q in questions]
        assert len(questions) == count and styles[0] == "hr" and styles[-1] == "closing" and "technical" in styles
        assert questions[-1]["question"] == CLOSING[0] and "guide" not in questions[-1]


def test_new_questions_come_first(client):
    first, second = asked(client, count=8), asked(client, count=8)
    assert set(first) & set(second) == {interview.HR[0][0]}


def test_weak_answers_come_again(client):
    assert start(client, kind="weak").status_code == 400
    run = start(client).json
    link = f"/api/interviews/{run['id']}/answer"
    client.post(link, json={"place": 0, "answer": "I am Test and I like cricket."})
    good = "I built a project in a team. For example I learned Python in a course, used the skill at college, and 200 students use the result every day. It was hard, but we tested it well and I am proud of it."
    client.post(link, json={"place": 1, "answer": good})
    scores = [q["feedback"]["score"] for q in client.get(f"/api/interviews/{run['id']}").json["questions"][:2]]
    weak = asked(client, kind="weak", count=10)
    assert weak == [run["questions"][i]["question"] for i in sorted((0, 1), key=lambda i: scores[i]) if scores[i] < 7]
    again = start(client, kind="weak").json                                    # a better try takes it from the list
    with_ai = {"score": 9, "good": ["Clear."], "better": []}
    import pytest
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(chat, "whole_answer", lambda *a, **k: json.dumps(with_ai))
        for place in range(len(again["questions"])):
            client.post(f"/api/interviews/{again['id']}/answer", json={"place": place, "answer": good})
    assert start(client, kind="weak").status_code == 400


def test_weak_company_questions_stay_paid():
    old = [([{"question": "Q", "guide": "g", "words": "w", "style": "company"}], {"0": {"feedback": {"score": 2}}})]
    assert len(interview.weak_ones(old, 5)) == 1 and interview.weak_ones(old, 5, companies=False) == []


def test_better_version_and_skills():
    reply = {"say": "Oh.", "next": "Why?", "score": 6, "good": ["a"], "better": ["b"], "parts": {"content": 7, "order": 6, "proof": 3, "language": 8}, "improved": "I built it with [number] friends."}
    found = interview.read_reply(json.dumps(reply))
    assert found["parts"]["proof"] == 3 and found["improved"].startswith("I built it")
    for wrong in (None, {"content": 5}, reply["parts"] | {"order": 11}, reply["parts"] | {"order": "6"}, reply["parts"] | {"order": True}):
        assert interview.read_reply(json.dumps(reply | {"parts": wrong}))["parts"] is None


def test_closing_question():
    q = interview._question(*CLOSING, "closing")
    assert "anything else" in interview.prompt(q) and "no questions" in interview.coach(q)[0]


def test_no_invented_stories():
    hr, technical = interview._question("Q", "g", "w", "hr"), interview._question("Q", "g", None, "technical")
    f = lambda text, proof: {"improved": text, "parts": {"content": 3, "order": 3, "proof": proof, "language": 3}}
    assert interview.honest(f("I led ten people.", 1), hr)["improved"] == ""
    assert interview.honest(f("I led [how many] people.", 1), hr)["improved"] and interview.honest(f("I led ten people.", 8), hr)["improved"]
    assert interview.honest(f("A stack is last in, first out.", 1), technical)["improved"]
    said = "We were 5 people and saved thirty percent water."
    assert interview.honest(f("I led five people and saved 30 percent of the water.", 8), hr, said)["improved"]
    assert interview.honest(f("I learned [the tool] in two days.", 8), hr, said)["improved"] == ""
    assert interview.honest(f("I learned it in [2] days.", 8), hr, said)["improved"]
    assert interview.honest(f("For example, in my smart irrigation project we used a stack.", 1), technical, "A stack is a list.")["improved"] == ""
    assert interview.honest(f("In my project I used a stack for undo.", 8), technical, "I used it in my project.")["improved"]


def test_example_to_read_aloud(client, monkeypatch):
    whole = "I'm in my final year of [electronics], and I like to build useful things. Last year I built [a smart irrigation system] with [two friends]. " + "I wrote the code and tested it every day. " * 4 + "In the end it saved [thirty percent] of the water."
    asked = []
    monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: asked.append(text) or whole)
    number = start(client, training=True).json["id"]
    link = f"/api/interviews/{number}/example/"
    assert client.post(link + "0", json={}).json == {"text": interview.FIRST_EXAMPLE, "by": "ai"} and not asked                                  # there at once
    assert client.post(link + "1", json={}).json == {"text": whole, "by": "ai"} == client.post(link + "1", json={}).json and len(asked) == 1       # written once
    assert client.post(link + "99", json={}).status_code == 404 == client.post(f"/api/interviews/{start(client).json['id']}/example/0", json={}).status_code        # not in a real interview
    monkeypatch.setattr(chat, "whole_answer", lambda rules, text, quick: "")
    tell = lambda answer: client.post(f"/api/interviews/{number}/answer", json={"place": 1, "answer": answer}).json["questions"][1]["feedback"]["better"]
    assert "your own facts" in tell(whole.replace("[", "").replace("]", ""))[0]
    assert "your own facts" not in " ".join(tell("I study computer science. I built a library app with one friend, and forty students use it now."))
    q = {"style": "hr", "guide": "The points."}
    for wrong in ("", "Too short.", whole.replace("]", "", 1), "word " * 200 + "."):
        assert interview.read_example(wrong, q) == {"text": "The points.", "by": "rules"}
