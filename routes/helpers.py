"""Small functions shared by the route files."""
import json

from flask import abort, request

from pipeline.exams import subject
from pipeline.run_code import starter
from pipeline.sections import public_data

QUESTION_SQL = """
    SELECT q.id, q.topic_id, q.section, q.difficulty, q.question, q.data, q.reported,
           EXISTS (SELECT 1 FROM bookmarks b WHERE b.question_id = q.id AND b.user_id = me()) AS bookmarked,
           (SELECT correct FROM attempts a WHERE a.question_id = q.id AND a.user_id = me() ORDER BY a.id DESC LIMIT 1) AS last, t.name AS topic, s.title AS source_title, s.url AS source_url
    FROM questions q JOIN topics t ON t.id = q.topic_id AND may_see(t.key) LEFT JOIN sources s ON s.id = q.source_id
"""


def json_body():
    """The JSON sent by the browser. Must be an object like {...}."""
    body = request.get_json()
    if not isinstance(body, dict):
        abort(400, "Expected a JSON object.")
    return body


def whole_number(value, low, high, name):
    # type() is used because True counts as an int in Python
    if type(value) is not int or not low <= value <= high:
        abort(400, f"{name} must be a whole number from {low} to {high}.")
    return value


def get_question(db, question_id):
    row = db.execute(QUESTION_SQL + " WHERE q.id = ?", (question_id,)).fetchone()
    return row or abort(404, "Question not found.")


def question_json(row, with_answer=False):
    """What the browser gets. The answer stays on the server unless with_answer is True."""
    data = json.loads(row["data"])
    result = {name: row[name] for name in ("id", "topic_id", "topic", "section", "difficulty", "question",
                                           "bookmarked", "last", "reported", "source_title", "source_url")}
    result["source_title"] = row["source_title"] or ("PrepGenie practice question" if data.get("area") else "Your upload" if data.get("uploaded") else "Built-in practice")
    result["area"] = subject(row, data)
    result["past"] = bool(data.get("past"))
    result["public"] = public_data(row["section"], data)
    if row["section"] == "coding":
        result["starter"] = starter(data["solution"])
    if with_answer:
        result["answer"] = data
    return result
