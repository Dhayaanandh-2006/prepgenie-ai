"""The study plan and the 10 daily questions."""
import json
import random
from datetime import datetime, timedelta, timezone

from flask import Blueprint, abort, jsonify

from database import connect
from pipeline.companies import COMPANIES, GENERAL, general_questions
from pipeline.exams import GRADED, subject
from pipeline.plan import LANGUAGES, MOST_DAYS, make_plan, read_date
from routes.helpers import QUESTION_SQL, json_body, question_json, whole_number
from routes.upload import save_set

plan_routes = Blueprint("plan", __name__, url_prefix="/api")
INDIA = timezone(timedelta(hours=5, minutes=30))
DAILY = 10
MOST_WRONG = 3                          # so many of the daily questions repeat something that was wrong
GROUPS = [("Numbers",), ("Reasoning",), ("English",), ("Programming", "Data structures", "Databases", "Operating systems", "Networks", "Code output")]


def today():
    return datetime.now(INDIA).date()


# ---- The plan ----
@plan_routes.get("/plan")
def show_plan():
    with connect() as db:
        row = db.execute("SELECT * FROM plans WHERE user_id = me()").fetchone()
        answered = {"daily:" + r["day"] for r in db.execute("SELECT day FROM daily WHERE user_id = me() AND finished_at IS NOT NULL")}
    companies = {key: c["name"] for key, c in COMPANIES.items()}
    choices = {"languages": {key: name for key, (name, _) in LANGUAGES.items()}, "companies": companies, "today": today().isoformat()}
    if not row:
        return jsonify(plan=None, **choices)
    setup, done = json.loads(row["setup"]), set(json.loads(row["done"])) | answered          # finished daily questions tick themselves
    company = setup["company"]
    days = make_plan(read_date(setup["start"]), read_date(setup["drive"]), setup["language"], setup["hours"], (company, companies[company]) if company in companies else None)
    for day in days:
        for task in day["tasks"]:
            task["done"] = task["key"] in done
    return jsonify(plan=days, setup=setup, left=(read_date(setup["drive"]) - today()).days, **choices)


@plan_routes.post("/plan")
def save_plan():
    body = json_body()
    drive, now = read_date(body.get("drive")), today()
    if not drive or not 1 <= (drive - now).days <= MOST_DAYS:
        abort(400, "Choose a day in the next 12 months for the drive.")
    if str(body.get("language")) not in LANGUAGES:
        abort(400, "Choose a language.")
    if body.get("company") and str(body["company"]) not in COMPANIES:
        abort(400, "This company is not on the list yet.")
    setup = {"start": now.isoformat(), "drive": drive.isoformat(), "language": body["language"], "hours": whole_number(body.get("hours"), 1, 4, "Hours a day"), "company": body.get("company") or ""}
    with connect() as db:                                      # finished topics stay finished in the new plan
        db.execute("INSERT INTO plans (user_id, setup, done) VALUES (me(), ?, '[]') ON CONFLICT (user_id) DO UPDATE SET setup = excluded.setup", (json.dumps(setup),))
    return show_plan()


@plan_routes.post("/plan/task")
def tick_task():
    body = json_body()
    key = str(body.get("key", ""))[:120]
    with connect() as db:
        row = db.execute("SELECT done FROM plans WHERE user_id = me()").fetchone() or abort(404, "You have no plan yet.")
        done = [k for k in json.loads(row["done"]) if k != key] + ([key] if body.get("done") and key else [])
        db.execute("UPDATE plans SET done = ? WHERE user_id = me()", (json.dumps(done[-3000:]),))
    return jsonify(ok=True)


@plan_routes.get("/today")
def short_view():
    """For the home page. It does not choose the daily questions yet."""
    with connect() as db:
        finished = {r["day"] for r in db.execute("SELECT day FROM daily WHERE user_id = me() AND finished_at IS NOT NULL")}
    seen, day = show_plan().json, today()
    tasks = next((d["tasks"] for d in seen["plan"] or [] if d["date"] == day.isoformat()), [])
    return jsonify(streak=_streak(finished, day), finished=day.isoformat() in finished, left=seen.get("left"), tasks=tasks)


# ---- The daily questions ----
@plan_routes.get("/daily")
def daily():
    day = today()
    with connect() as db:
        row = db.execute("SELECT * FROM daily WHERE user_id = me() AND day = ?", (day.isoformat(),)).fetchone()
    if not row:
        topic_id = save_set(GENERAL["topic"], general_questions(), GENERAL["about"])["topic_id"]
        with connect() as db:
            db.execute("INSERT OR IGNORE INTO daily (user_id, day, question_ids) VALUES (me(), ?, ?)", (day.isoformat(), json.dumps(_choose(db, topic_id))))
            row = db.execute("SELECT * FROM daily WHERE user_id = me() AND day = ?", (day.isoformat(),)).fetchone()
    with connect() as db:
        questions = []
        for question_id in json.loads(row["question_ids"]):
            q = db.execute(QUESTION_SQL + " WHERE q.id = ?", (question_id,)).fetchone()
            if q:
                now = db.execute("SELECT correct FROM attempts WHERE question_id = ? AND user_id = me() AND created_at >= ? ORDER BY id DESC LIMIT 1", (question_id, row["created_at"])).fetchone()
                questions.append(question_json(q) | {"last": now["correct"] if now else None})
        if not row["finished_at"] and questions and all(q["last"] is not None for q in questions):
            db.execute("UPDATE daily SET finished_at = CURRENT_TIMESTAMP WHERE user_id = me() AND day = ?", (day.isoformat(),))
        finished = {r["day"] for r in db.execute("SELECT day FROM daily WHERE user_id = me() AND finished_at IS NOT NULL")}
    return jsonify(questions=questions, streak=_streak(finished, day), best=_best(finished), finished=day.isoformat() in finished,
                   days=[{"day": d.isoformat(), "done": d.isoformat() in finished} for d in (day - timedelta(days=n) for n in range(13, -1, -1))])


def _choose(db, topic_id):
    """Some questions that were wrong before, and new ones from each group of subjects."""
    marks = ", ".join("?" * len(GRADED))
    wrong = db.execute(QUESTION_SQL + f" WHERE q.reported = 0 AND q.section IN ({marks}) AND (SELECT correct FROM attempts WHERE question_id = q.id AND user_id = me() ORDER BY id DESC LIMIT 1) = 0"
                       " ORDER BY RANDOM() LIMIT ?", (*GRADED, MOST_WRONG)).fetchall()
    picked = [r["id"] for r in wrong]
    rows = db.execute(QUESTION_SQL + f" WHERE q.reported = 0 AND q.topic_id = ? AND q.section IN ({marks}) ORDER BY q.id", (topic_id, *GRADED)).fetchall()
    random.shuffle(rows)
    rows.sort(key=lambda r: r["last"] is not None)                 # new questions first
    groups = [[r["id"] for r in rows if subject(r, json.loads(r["data"])) in group and r["id"] not in picked] for group in GROUPS]
    while len(picked) < DAILY and any(groups):
        for group in groups:
            if group and len(picked) < DAILY:
                picked.append(group.pop(0))
    return picked


def _streak(finished, day):
    """Finished days in a row. Today counts if it is finished, and is not a gap if it is not finished yet."""
    count, day = 0, day if day.isoformat() in finished else day - timedelta(days=1)
    while day.isoformat() in finished:
        count, day = count + 1, day - timedelta(days=1)
    return count


def _best(finished):
    return max((_streak(finished, read_date(day)) for day in finished), default=0)
