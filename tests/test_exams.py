"""Exam-style tests, their parts and the report."""
import json

import pytest

from database import connect
from pipeline.companies import COMPANIES, company_questions
from pipeline.exams import GRADED, report


def right_answer(question_id):
    with connect() as db:
        row = db.execute("SELECT section, data FROM questions WHERE id = ?", (question_id,)).fetchone()
    data = json.loads(row["data"])
    return str({"mcq": data.get("correct_index"), "quantitative": data.get("final_value"), "output": data.get("answer")}[row["section"]])


@pytest.mark.parametrize("name", COMPANIES)
def test_every_part_of_an_exam_has_questions(name):
    subjects = {q["area"] for q in company_questions(name) if q["section"] in GRADED}
    for part, wanted, count, minutes in COMPANIES[name]["exam"]:
        assert subjects & set(wanted) and count > 0 and minutes > 0, part


def test_company_exam_and_report(client):
    test = client.post("/api/mocks", json={"company": "tcs"}).json
    assert test["title"] == "TCS style test" and [p["name"] for p in test["parts"]] == ["Numbers", "English", "Reasoning"]
    assert sum(p["count"] for p in test["parts"]) == len(test["questions"]) and "correct_index" not in json.dumps(test["questions"])
    first, second = test["parts"][0]["count"], test["parts"][1]["count"]
    assert {q["area"] for q in test["questions"][:first]} == {"Numbers"} and {q["area"] for q in test["questions"][first:first + second]} == {"English"}

    assert client.get(f"/api/mocks/{test['id']}").status_code == 404                  # no solutions before the end
    ids = [q["id"] for q in test["questions"]]
    answers = {str(i): right_answer(i) for i in ids[:first]}
    sent = {"answers": answers, "times": {str(ids[0]): 61.4, str(ids[1]): -5, str(ids[2]): 10**9, "x": 3, str(ids[3]): "a"}}
    assert client.post(f"/api/mocks/{test['id']}/submit", json=sent).json["id"] == test["id"]

    seen = client.get(f"/api/mocks/{test['id']}").json
    assert seen["right"] == first and seen["skipped"] == len(ids) - first and seen["score"] == pytest.approx(first / len(ids))
    assert [r["seconds"] for r in seen["results"][:4]] == [61, 0, test["minutes"] * 60, 0]       # impossible times are cut
    assert {a["name"]: a["score"] for a in seen["areas"]} == {"Numbers": 1, "English": 0, "Reasoning": 0}
    assert {a["name"] for a in seen["next"]} == {"English", "Reasoning"} and "empty" in seen["next"][0]["text"]

    again = client.post("/api/mocks", json={"company": "tcs"}).json["id"]
    client.post(f"/api/mocks/{again}/submit", json={"answers": {}})
    assert [b["id"] for b in client.get(f"/api/mocks/{again}").json["before"]] == [test["id"]]
    assert [t["id"] for t in client.get("/api/mocks").json] == [again, test["id"]]
    assert client.get(f"/report/{again}").status_code == 200 and client.get("/api/mocks/999").status_code == 404
    assert client.post("/api/mocks", json={"company": "nobody"}).status_code == client.post("/api/mocks", json={"company": ["x"]}).status_code == 404


def test_reports_are_private(client):
    test = client.post("/api/mocks", json={"company": "zoho"}).json["id"]
    client.post(f"/api/mocks/{test}/submit", json={"answers": {}})
    other = client.application.test_client()
    other.post("/api/signup", json={"name": "Ann", "email": "ann@example.com", "password": "long enough"})
    assert other.get(f"/api/mocks/{test}").status_code == 404 and other.get("/api/mocks").json == []
    assert other.post("/api/mocks", json={"company": "zoho"}).status_code == 403      # a paid section
    assert 'data-exam="zoho"' in client.get("/mock").text and 'data-exam="zoho"' not in other.get("/mock").text


def test_advice():
    one = lambda i, **more: {"id": i, "area": "Numbers", "given": "1", "was_correct": False, **more}
    text = lambda results, times: report(results, times, 10)["next"][0]["text"]
    assert "fast" in text([one(1), one(2)], {"1": 5, "2": 5})
    assert "long" in text([one(1), one(2)], {"1": 500, "2": 500})
    assert "clock" in text([one(1, given="", was_correct=None), one(2, given="", was_correct=None)], {})
    empty = report([one(1, was_correct=None)], {}, 10)                                 # only a written answer: no score
    assert empty["score"] is None and empty["written"] == 1 and empty["next"] == []


def test_old_saved_questions_get_their_subject(client):
    topic = client.post("/api/companies/tcs", json={}).json["topic_id"]
    with connect() as db:
        db.execute("UPDATE questions SET data = json_remove(data, '$.area') WHERE topic_id = ?", (topic,))
    client.post("/api/companies/tcs", json={})
    assert "English" in {q["area"] for q in client.get(f"/api/topics/{topic}").json["questions"]}
