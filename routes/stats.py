"""Numbers for the Progress, Weak Topics and API Usage pages."""
from datetime import datetime, timezone

from flask import Blueprint, abort, g, jsonify

import config
from ai.usage import cost_today
from database import connect
from ml.weak_topics import analyse
from pipeline.sections import SECTIONS
from routes.helpers import QUESTION_SQL, question_json

stats_routes = Blueprint("stats", __name__, url_prefix="/api")


@stats_routes.get("/progress")
def progress():
    joined = "FROM attempts a JOIN questions q ON q.id = a.question_id JOIN topics t ON t.id = q.topic_id WHERE a.user_id = me()"
    counts = "COUNT(*) AS attempts, SUM(a.correct) AS right_count"
    with connect() as db:
        total = db.execute(f"SELECT {counts} {joined}").fetchone()
        topics = db.execute(f"SELECT t.name, {counts} {joined} GROUP BY t.id ORDER BY attempts DESC").fetchall()
        sections = db.execute(f"SELECT q.section, {counts} {joined} GROUP BY q.section").fetchall()
        # "Wrong" means the LATEST attempt was wrong, so a corrected question leaves the list.
        retry = db.execute(QUESTION_SQL + """
            WHERE (SELECT correct FROM attempts WHERE question_id = q.id AND user_id = me() ORDER BY id DESC LIMIT 1) = 0
            ORDER BY q.id DESC LIMIT 50""").fetchall()
        saved = db.execute(QUESTION_SQL + " WHERE q.id IN (SELECT question_id FROM bookmarks WHERE user_id = me()) ORDER BY q.id DESC LIMIT 50").fetchall()
    return jsonify(
        attempts=total["attempts"], right=total["right_count"] or 0,
        topics=[_accuracy(r["name"], r) for r in topics],
        sections=[_accuracy(SECTIONS[r["section"]]["name"], r) for r in sections],
        retry=[question_json(r) for r in retry], bookmarks=[question_json(r) for r in saved],
    )


def _accuracy(name, row):
    return {"name": name, "attempts": row["attempts"], "right": row["right_count"],
            "accuracy": row["right_count"] / row["attempts"]}


@stats_routes.get("/weak-topics")
def weak_topics():
    with connect() as db:
        rows = db.execute(
            "SELECT q.topic_id, t.name AS topic, q.section, q.difficulty, a.correct, a.created_at"
            " FROM attempts a JOIN questions q ON q.id = a.question_id JOIN topics t ON t.id = q.topic_id"
            " WHERE a.user_id = me() ORDER BY a.id").fetchall()
    now = datetime.now(timezone.utc).replace(tzinfo=None)     # SQLite saves UTC time
    return jsonify(analyse([dict(r) for r in rows], now))


@stats_routes.get("/usage")
def usage():
    if not g.user["is_owner"]:
        abort(404)                               # only for the admin
    sums = ("COUNT(*) AS calls, COALESCE(SUM(input_tokens), 0) AS input_tokens,"
            " COALESCE(SUM(output_tokens), 0) AS output_tokens,"
            " COALESCE(SUM(searches), 0) AS searches, COALESCE(SUM(cost_usd), 0) AS cost")
    with connect() as db:
        total = db.execute(f"SELECT {sums} FROM api_usage").fetchone()
        purposes = db.execute(f"SELECT purpose, {sums} FROM api_usage GROUP BY purpose"
                              " ORDER BY cost DESC, output_tokens DESC").fetchall()
    return jsonify(
        provider="claude" if config.AI_PROVIDER == "claude" else "free",
        model={"claude": config.CLAUDE_MODEL, "web": "Web search (no AI)"}.get(config.AI_PROVIDER, config.OLLAMA_MODEL),
        today=cost_today(), limit=config.DAILY_COST_LIMIT_USD,
        total=dict(total), purposes=[dict(p) for p in purposes],
    )
