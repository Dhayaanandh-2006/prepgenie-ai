"""Mock test: pick mixed questions, then grade them on the server after submitting."""
import json
import random

from flask import Blueprint, abort, jsonify

from database import connect
from pipeline.duplicates import one_per_pattern
from pipeline.grading import is_correct
from routes.helpers import QUESTION_SQL, get_question, json_body, question_json, whole_number

mock_routes = Blueprint("mock", __name__, url_prefix="/api/mocks")


@mock_routes.post("")
def start_mock():
    body = json_body()
    count = whole_number(body.get("count"), 1, 50, "Number of questions")
    minutes = whole_number(body.get("minutes"), 1, 180, "Minutes")
    topic_id = body.get("topic_id")                  # None = all topics
    if topic_id is not None:
        whole_number(topic_id, 1, 2**31, "Topic")
    with connect() as db:
        rows = db.execute(QUESTION_SQL + " WHERE q.reported = 0 AND (? IS NULL OR q.topic_id = ?)",
                          (topic_id, topic_id)).fetchall()
        if not rows:
            abort(400, "There are no saved questions yet. Search for a topic first.")
        picked = _mix(rows, count)
        mock_id = db.execute("INSERT INTO mocks (question_ids, minutes, user_id) VALUES (?, ?, me())",
                             (json.dumps([r["id"] for r in picked]), minutes)).lastrowid
    # Answers are NOT included here.
    return jsonify(id=mock_id, minutes=minutes, questions=[question_json(r) for r in picked])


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
    answers = json_body().get("answers")             # {"question id": "given answer"}
    if not isinstance(answers, dict):
        abort(400, "answers must be an object.")
    results = []
    with connect() as db:
        mock = db.execute("SELECT * FROM mocks WHERE id = ? AND user_id = me()", (mock_id,)).fetchone()
        if not mock:
            abort(404, "Mock test not found.")
        # Checking and marking in one UPDATE means a double click cannot submit twice.
        if db.execute("UPDATE mocks SET submitted_at = CURRENT_TIMESTAMP"
                      " WHERE id = ? AND submitted_at IS NULL", (mock_id,)).rowcount == 0:
            abort(409, "This test was already submitted.")
        for question_id in json.loads(mock["question_ids"]):
            row = get_question(db, question_id)
            given = str(answers.get(str(question_id), "")).strip()[:2000]
            correct = is_correct(row["section"], json.loads(row["data"]), given) if given else None
            if correct is not None:                  # skipped and written answers are not saved here
                db.execute("INSERT INTO attempts (question_id, correct, mode, user_id) VALUES (?, ?, 'mock', me())",
                           (question_id, correct))
            results.append({**question_json(row, with_answer=True), "given": given, "was_correct": correct})
    return jsonify(results=results)
