"""Actions on one question: view answer, right/wrong, bookmark, report."""
import json

from flask import Blueprint, abort, jsonify

from database import connect
from pipeline.grading import is_correct
from routes.helpers import get_question, json_body, question_json

practice_routes = Blueprint("practice", __name__, url_prefix="/api/questions/<int:question_id>")


@practice_routes.post("/answer")
def view_answer(question_id):
    """Send the solved answer. If the student tried it first, also say if they were right."""
    given = json_body().get("given")
    with connect() as db:
        row = get_question(db, question_id)
    result = question_json(row, with_answer=True)
    result["was_correct"] = None
    if given not in (None, ""):
        result["was_correct"] = is_correct(row["section"], json.loads(row["data"]), str(given)[:2000])
    return jsonify(result)


@practice_routes.post("/attempt")
def save_attempt(question_id):
    body = json_body()
    if type(body.get("correct")) is not bool:
        abort(400, "correct must be true or false.")
    # Written mock questions are marked by the student, so they arrive here too.
    mode = "mock" if body.get("mode") == "mock" else "practice"
    with connect() as db:
        get_question(db, question_id)
        db.execute("INSERT INTO attempts (question_id, correct, mode, user_id) VALUES (?, ?, ?, me())",
                   (question_id, body["correct"], mode))
    return jsonify(ok=True)


@practice_routes.post("/bookmark")
def bookmark(question_id):
    saved = bool(json_body().get("saved"))
    with connect() as db:
        get_question(db, question_id)
        db.execute("INSERT OR IGNORE INTO bookmarks VALUES (me(), ?)" if saved else "DELETE FROM bookmarks WHERE user_id = me() AND question_id = ?", (question_id,))
    return jsonify(saved=saved)


@practice_routes.post("/report")
def report(question_id):
    reason = str(json_body().get("reason", "")).strip()[:500]
    if not reason:
        abort(400, "Write what is wrong with the answer.")
    with connect() as db:
        get_question(db, question_id)
        # Reported questions stay visible with a warning, but are left out of mock tests.
        db.execute("UPDATE questions SET reported = 1, report_reason = ? WHERE id = ?", (reason, question_id))
    return jsonify(ok=True)
