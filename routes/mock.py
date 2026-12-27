"""Mock tests: pick the questions, grade them on the server after submitting, and keep the reports."""
import json
import random

from flask import Blueprint, abort, g, jsonify

from database import connect
from pipeline.companies import COMPANIES, GENERAL, general_questions
from pipeline.duplicates import one_per_pattern
from pipeline.exams import GENERAL_EXAM, GRADED, pick_parts, report, subject
from pipeline.grading import is_correct
from routes.helpers import QUESTION_SQL, json_body, question_json, whole_number
from routes.payments import has_access
from routes.upload import save_company, save_set

mock_routes = Blueprint("mock", __name__, url_prefix="/api/mocks")


@mock_routes.post("")
def start_mock():
    """Body: {"company": "tcs"} for a test in the style of a company, or {"topic_id", "count", "minutes"}."""
    body = json_body()
    if body.get("company") == "general":             # free for everybody
        title, parts = _set_test("General placement test", GENERAL_EXAM, save_set(GENERAL["topic"], general_questions(), GENERAL["about"])["topic_id"])
    elif body.get("company") is not None:
        title, parts = _company_test(body["company"])
    else:
        title, parts = _quick_test(body)
    ids = [r["id"] for p in parts for r in p["questions"]]
    minutes = sum(p["minutes"] for p in parts)
    plan = [{"name": p["name"], "minutes": p["minutes"], "count": len(p["questions"])} for p in parts]
    with connect() as db:
        mock_id = db.execute("INSERT INTO mocks (question_ids, minutes, title, parts, user_id) VALUES (?, ?, ?, ?, me())",
                             (json.dumps(ids), minutes, title, json.dumps(plan))).lastrowid
    # Answers are NOT included here.
    return jsonify(id=mock_id, title=title, minutes=minutes, parts=plan, questions=[question_json(r) for p in parts for r in p["questions"]])


def _quick_test(body):
    count = whole_number(body.get("count"), 1, 50, "Number of questions")
    minutes = whole_number(body.get("minutes"), 1, 180, "Minutes")
    topic_id = body.get("topic_id")                  # None = all topics
    if topic_id is not None:
        whole_number(topic_id, 1, 2**31, "Topic")
    with connect() as db:
        rows = db.execute(QUESTION_SQL + " WHERE q.reported = 0 AND (? IS NULL OR q.topic_id = ?)", (topic_id, topic_id)).fetchall()
    if not rows:
        abort(400, "There are no saved questions yet. Search for a topic first.")
    return (rows[0]["topic"] if topic_id else "Mixed test"), [{"name": "Questions", "minutes": minutes, "questions": _mix(rows, count)}]


def _company_test(name):
    company = COMPANIES.get(name) if isinstance(name, str) else None
    if not company:
        abort(404, "This company is not on the list yet.")
    if not has_access(g.user):
        abort(403, "The Companies section is paid. Open the Companies page to unlock it.")
    return _set_test(f"{company['name']} style test", company["exam"], save_company(name)["topic_id"])


def _set_test(title, exam, topic_id):
    with connect() as db:
        rows = db.execute(QUESTION_SQL + f" WHERE q.reported = 0 AND q.topic_id = ? AND q.section IN ({', '.join('?' * len(GRADED))})", (topic_id, *GRADED)).fetchall()
    rows = [dict(r) | {"area": subject(r, json.loads(r["data"]))} for r in rows]
    parts = pick_parts(rows, exam, _mix)
    if not parts:
        abort(400, "There are no questions for this test yet.")
    return title, parts


def _mix(rows, count):
    """Take one question from each section in turn, so the test is mixed."""
    groups = {}
    rows = one_per_pattern([dict(r) | {"q": json.loads(r["data"]) | {"question": r["question"]}}
                            for r in random.sample(rows, len(rows))], pattern_of=lambda r: r["q"])
    for row in rows:                                 # random order, no two questions of the same kind
        groups.setdefault(row["section"], []).append(row)
    picked = []
    while len(picked) < min(count, len(rows)):
        for group in groups.values():
            if group and len(picked) < count:
                picked.append(group.pop())
    return picked


@mock_routes.post("/<int:mock_id>/submit")
def submit_mock(mock_id):
    body = json_body()
    answers, times = body.get("answers"), body.get("times", {})      # {"question id": "given answer"}, {"question id": seconds}
    if not isinstance(answers, dict) or not isinstance(times, dict):
        abort(400, "answers must be an object.")
    with connect() as db:
        mock = _own_mock(db, mock_id)
        # Checking and marking in one UPDATE means a double click cannot submit twice.
        if db.execute("UPDATE mocks SET submitted_at = CURRENT_TIMESTAMP WHERE id = ? AND submitted_at IS NULL", (mock_id,)).rowcount == 0:
            abort(409, "This test was already submitted.")
        ids = [str(i) for i in json.loads(mock["question_ids"])]
        given = {i: str(answers.get(i, "")).strip()[:2000] for i in ids}
        longest = mock["minutes"] * 60
        seconds = {i: round(min(max(times[i], 0), longest)) for i in ids if type(times.get(i)) in (int, float)}
        results = _results(db, ids, given)
        for r in results:
            if r["was_correct"] is not None:         # skipped and written answers are not saved here
                db.execute("INSERT INTO attempts (question_id, correct, mode, user_id) VALUES (?, ?, 'mock', me())", (r["id"], r["was_correct"]))
        db.execute("UPDATE mocks SET answers = ?, times = ?, score = ? WHERE id = ?",
                   (json.dumps(given), json.dumps(seconds), report(results, seconds, mock["minutes"])["score"], mock_id))
    return jsonify(id=mock_id, results=results)


@mock_routes.get("")
def old_tests():
    """The submitted tests of this person, the newest first."""
    with connect() as db:
        rows = db.execute("SELECT id, title, minutes, score, submitted_at, question_ids FROM mocks"
                          " WHERE user_id = me() AND submitted_at IS NOT NULL AND answers IS NOT NULL ORDER BY id DESC LIMIT 50").fetchall()
    return jsonify([{**dict(r), "question_ids": None, "title": r["title"] or "Mock test", "count": len(json.loads(r["question_ids"]))} for r in rows])


@mock_routes.get("/<int:mock_id>")
def one_test(mock_id):
    """The report of a submitted test."""
    with connect() as db:
        mock = _own_mock(db, mock_id)
        if not mock["submitted_at"] or mock["answers"] is None:
            abort(404, "This test has no report.")
        times = json.loads(mock["times"])
        results = _results(db, [str(i) for i in json.loads(mock["question_ids"])], json.loads(mock["answers"]))
        before = db.execute("SELECT id, score, submitted_at FROM mocks WHERE user_id = me() AND title = ? AND id < ? AND score IS NOT NULL ORDER BY id DESC LIMIT 8",
                            (mock["title"], mock_id)).fetchall()
    for r in results:
        r["seconds"] = times.get(str(r["id"]), 0)
    return jsonify(id=mock_id, title=mock["title"] or "Mock test", minutes=mock["minutes"], submitted_at=mock["submitted_at"], parts=json.loads(mock["parts"] or "[]"),
                   before=[dict(b) for b in reversed(before)], results=results, **report(results, times, mock["minutes"]))


def _own_mock(db, mock_id):
    return db.execute("SELECT * FROM mocks WHERE id = ? AND user_id = me()", (mock_id,)).fetchone() or abort(404, "Mock test not found.")


def _results(db, ids, given):
    """The questions with their answers and marks. A question that this person may not see any more is left out."""
    results = []
    for i in ids:
        row = db.execute(QUESTION_SQL + " WHERE q.id = ?", (int(i),)).fetchone()
        if row:
            answer = given.get(i, "")
            correct = is_correct(row["section"], json.loads(row["data"]), answer) if answer else None
            results.append({**question_json(row, with_answer=True), "given": answer, "was_correct": correct})
    return results
