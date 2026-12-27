"""The student's own questions: check them first, then save them in a topic."""
import json

from flask import Blueprint, abort, g, jsonify

import config
from database import connect
from pipeline.duplicates import full_text
from pipeline.jobs import topic_key
from pipeline.research import UPLOAD_NOTE, save_topic
from pipeline.sections import SECTIONS
from pipeline.companies import COMPANIES, company_questions
from routes.payments import COMPANY_TOPICS, has_access
from pipeline.upload import read_upload
from routes.helpers import json_body

upload_routes = Blueprint("upload", __name__, url_prefix="/api")


@upload_routes.post("/upload")
def upload():
    body = json_body()
    topic, text = " ".join(str(body.get("topic", "")).split()), body.get("text")
    if not isinstance(text, str) or not text.strip():
        abort(400, "Choose a file or paste some questions first.")
    questions, problems = read_upload(text)
    if not body.get("save"):                   # only a check: show what was understood
        return jsonify(problems=problems, questions=[
            {"question": q["question"], "type": SECTIONS[q["section"]]["name"], "answer": _short_answer(q)} for q in questions])
    if not 2 <= len(topic) <= config.MAX_TOPIC_LENGTH:
        abort(400, f"Type a topic with 2 to {config.MAX_TOPIC_LENGTH} letters.")
    if topic_key(topic) in COMPANY_TOPICS:
        abort(400, "This name belongs to the Companies page. Choose another name.")
    if not questions:
        abort(400, "No question could be read. Check the format.")
    return jsonify(_save(topic, questions))


@upload_routes.post("/companies/<name>")
def company_set(name):
    """Puts the questions of a company into the saved topics. A second click changes nothing."""
    company = COMPANIES.get(name) or abort(404, "This company is not on the list yet.")
    if not has_access(g.user):
        abort(403, "The Companies section is paid. Open the Companies page to unlock it.")
    return jsonify(_save(company["topic"], company_questions(name), company["module"].ABOUT))


def _short_answer(q):
    if q["section"] == "mcq":
        return q["options"][q["correct_index"]]
    if q["section"] == "truefalse":
        return "True" if q["correct"] else "False"
    return f"{q['final_value']:g} {q['unit']}".strip() if q["section"] == "quantitative" else q["answer"]


def _save(topic, questions, about=None):
    same = lambda q: " ".join(full_text(q).lower().split())
    saved = 0
    with connect() as db:
        row = db.execute("SELECT id FROM topics WHERE key = ?", (topic_key(topic),)).fetchone()
        topic_id = row["id"] if row else save_topic(
            db, topic, topic_key(topic), {"explanation": UPLOAD_NOTE, "formulas": [], "key_points": [], **(about or {}), "sections": {}}, [])
        if row and about:                                    # the formulas of a company set can grow
            db.execute("UPDATE topics SET explanation = ?, formulas = ?, key_points = ? WHERE id = ?",
                       (about["explanation"], json.dumps(about["formulas"]), json.dumps(about["key_points"]), topic_id))
        old = {same({"question": r["question"], **json.loads(r["data"])}) for r in db.execute(
            "SELECT question, data FROM questions WHERE topic_id = ?", (topic_id,))}
        for q in questions:
            if same(q) in old:
                continue
            old.add(same(q))
            data = {k: v for k, v in q.items() if k not in ("section", "question", "difficulty")}
            db.execute("INSERT INTO questions (topic_id, section, difficulty, question, data) VALUES (?, ?, ?, ?, ?)",
                       (topic_id, q["section"], q["difficulty"], q["question"], json.dumps(data)))
            db.execute("UPDATE section_info SET suitable = 1 WHERE topic_id = ? AND section = ?", (topic_id, q["section"]))
            saved += 1
    return {"topic_id": topic_id, "saved": saved, "repeated": len(questions) - saved}
