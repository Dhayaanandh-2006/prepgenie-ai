"""Creating topics, following a job, and reading saved topics."""
import json

from flask import Blueprint, abort, jsonify, request

import config
from database import connect
from pipeline.duplicates import one_per_pattern
from pipeline.jobs import JOBS, Busy, start_job, topic_key
from pipeline.sections import DIFFICULTIES, SECTIONS
from routes.payments import COMPANY_TOPICS
from routes.helpers import QUESTION_SQL, json_body, question_json, whole_number

topic_routes = Blueprint("topics", __name__, url_prefix="/api")


@topic_routes.post("/generate")
def generate():
    body = json_body()
    topic = " ".join(str(body.get("topic", "")).split())
    if not 2 <= len(topic) <= config.MAX_TOPIC_LENGTH:
        abort(400, f"Type a topic with 2 to {config.MAX_TOPIC_LENGTH} letters.")
    if topic_key(topic) in COMPANY_TOPICS:
        abort(400, "This name belongs to the Companies page. Open it there.")
    difficulty = body.get("difficulty")
    if difficulty not in (*DIFFICULTIES, "mixed"):
        abort(400, "Choose a difficulty.")
    wanted = body.get("sections")
    if not isinstance(wanted, list) or not wanted or not all(isinstance(s, str) and s in SECTIONS for s in wanted):
        abort(400, "Choose at least one question type.")
    sections = [s for s in SECTIONS if s in wanted]          # fixed order, no repeats
    count = total = None
    if "total" in body:                                      # all together: the job shares them between the types
        total = whole_number(body["total"], 1, min(config.MAX_QUESTIONS_PER_REQUEST, config.MAX_PER_SECTION * len(sections)), "Number of questions")
    else:
        count = whole_number(body.get("count"), 1, config.MAX_PER_SECTION, "Questions per type")
        if count * len(sections) > config.MAX_QUESTIONS_PER_REQUEST:
            abort(400, f"That is {count * len(sections)} questions. The limit is "
                       f"{config.MAX_QUESTIONS_PER_REQUEST} at a time. Choose fewer types or questions.")

    # "Generate more" always makes new ones. Otherwise only make what is not saved yet.
    if total and not body.get("more"):
        topic_id, saved = _saved_questions(topic, difficulty, sections)
        total -= saved
        if total <= 0:
            return jsonify(topic_id=topic_id, job_id=None)
    elif not body.get("more"):
        topic_id, sections = _missing_sections(topic, difficulty, sections)
        if topic_id and not sections:
            return jsonify(topic_id=topic_id, job_id=None)   # everything is saved: opens instantly
    try:
        return jsonify(topic_id=None, job_id=start_job(topic, difficulty, sections, count, total))
    except Busy as error:
        abort(429, str(error))


def _saved_questions(topic, difficulty, sections):
    """The topic's id, and how many fitting questions it already has."""
    with connect() as db:
        row = db.execute("SELECT id FROM topics WHERE key = ? AND may_see(key)", (topic_key(topic),)).fetchone()
        if not row:
            return None, 0
        rows = db.execute(QUESTION_SQL + " WHERE q.topic_id = ? ORDER BY q.id", (row["id"],)).fetchall()
    return row["id"], sum(r["section"] in sections and difficulty in ("mixed", r["difficulty"]) for r in _different(rows))


def _missing_sections(topic, difficulty, sections):
    with connect() as db:
        row = db.execute("SELECT id FROM topics WHERE key = ? AND may_see(key)", (topic_key(topic),)).fetchone()
        if not row:
            return None, sections
        saved = {r["section"] for r in db.execute(
            "SELECT DISTINCT section FROM questions WHERE topic_id = ? AND (? = 'mixed' OR difficulty = ?)",
            (row["id"], difficulty, difficulty))}
        hidden = {r["section"] for r in db.execute(
            "SELECT section FROM section_info WHERE topic_id = ? AND suitable = 0", (row["id"],))}
    return row["id"], [s for s in sections if s not in saved | hidden]


@topic_routes.get("/jobs/<job_id>")
def job_progress(job_id):
    return jsonify(JOBS.get(job_id) or abort(404, "This job is gone, because the server was restarted."))


@topic_routes.get("/topics")
def recent_topics():
    with connect() as db:
        topics = db.execute("SELECT id, name FROM topics WHERE may_see(key) ORDER BY opened_at DESC, id DESC LIMIT 50").fetchall()
        return jsonify([{**dict(t), "questions": len(_different(db.execute(
            QUESTION_SQL + " WHERE q.topic_id = ? ORDER BY q.id", (t["id"],)).fetchall()))} for t in topics])


def _different(rows):
    """Older topics can hold many copies of one problem with other numbers. Show one of each; bookmarks win."""
    read = lambda row: json.loads(row["data"]) | {"question": row["question"]}
    own = [row for row in rows if json.loads(row["data"]).get("uploaded")]          # the student's own are never hidden
    rows = [row for row in rows if row not in own]
    kept = own + one_per_pattern(sorted(rows, key=lambda row: not row["bookmarked"]), lambda row: row["section"], read)
    return sorted(kept, key=lambda row: row["id"])


@topic_routes.get("/topics/<int:topic_id>")
def one_topic(topic_id):
    with_answers = request.args.get("answers") == "1"        # used by the Export page
    with connect() as db:
        topic = db.execute("SELECT * FROM topics WHERE id = ? AND may_see(key)", (topic_id,)).fetchone()
        if not topic:
            abort(404, "This topic does not exist.")
        db.execute("UPDATE topics SET opened_at = CURRENT_TIMESTAMP WHERE id = ?", (topic_id,))
        sources = db.execute("SELECT title, url, facts FROM sources WHERE topic_id = ? ORDER BY id", (topic_id,)).fetchall()
        hidden = db.execute("SELECT section, reason FROM section_info WHERE topic_id = ? AND suitable = 0", (topic_id,)).fetchall()
        questions = db.execute(QUESTION_SQL + " WHERE q.topic_id = ? ORDER BY q.id", (topic_id,)).fetchall()
    return jsonify(
        id=topic["id"], name=topic["name"], company=topic["key"] in COMPANY_TOPICS, explanation=topic["explanation"],
        formulas=json.loads(topic["formulas"]), key_points=json.loads(topic["key_points"]),
        sources=[{"title": s["title"], "url": s["url"], "facts": json.loads(s["facts"])} for s in sources],
        hidden=[dict(h) for h in hidden],
        questions=[question_json(q, with_answers) for q in _different(questions)],
    )
