"""Runs all steps in a background thread, so the page stays responsive.

The browser asks for the progress every second (see static/js/progress_bar.js).
"""
import json
import logging
import threading
import uuid

import config
from ai import get_ai
from ai.errors import AIError, BadOutput
from database import connect
from pipeline.check import check_questions
from pipeline.duplicates import full_text, remove_duplicates
from pipeline.research import UPLOAD_NOTE, fill_topic, research_topic, save_topic, summarise
from pipeline.sections import SECTIONS
from pipeline.write import write_questions

JOBS = {}                       # job id -> progress. Lives in memory only.
LOCK = threading.Lock()         # stops two requests from starting a job at the same moment


class Busy(Exception):
    pass


def topic_key(name):
    """' Ohm's  LAW ' and "ohm’s law" are the same topic."""
    return " ".join(name.lower().replace("’", "'").split())


def start_job(topic, difficulty, sections, count, total=None):
    """count = questions of each type. Or total = all together, shared between the types that suit the topic."""
    with LOCK:
        if any(job["stage"] not in ("ready", "error") for job in JOBS.values()):
            raise Busy("Another topic is being prepared. Please wait until it is ready.")
        job_id = uuid.uuid4().hex
        JOBS[job_id] = {"stage": "researching", "message": "Looking for reliable pages",
                        "topic_id": None, "done": 0, "total": len(sections), "notes": []}
    threading.Thread(target=_run, args=(job_id, topic, difficulty, sections, count, total), daemon=True).start()
    return job_id


def _run(job_id, topic, difficulty, sections, count, total=None):
    job = JOBS[job_id]
    try:
        ai = get_ai()
        topic_id = _find_or_create_topic(ai, job, topic)
        job["topic_id"] = topic_id
        counts = _share(topic_id, sections, total) if total else dict.fromkeys(sections, count)
        job["total"] = len(counts)
        for section, count in counts.items():
            _make_section(ai, job, topic_id, topic, section, difficulty, count)
            job["done"] += 1
        job.update(stage="ready", message="Your questions are ready")
    except (AIError, BadOutput) as error:
        job.update(stage="error", message=str(error))
    except Exception:
        logging.exception("Job failed")          # full details go to the terminal only
        job.update(stage="error", message="Something went wrong. See the terminal for details.")


def _share(topic_id, sections, total):
    """17 questions and 5 types that suit the topic: 4, 4, 3, 3, 3."""
    with connect() as db:
        suits = {r["section"] for r in db.execute("SELECT section FROM section_info WHERE topic_id = ? AND suitable = 1", (topic_id,))}
    sections = [s for s in sections if s in suits]
    if not sections:
        raise BadOutput("These kinds of questions do not suit this topic. Choose other kinds.")
    each, extra = divmod(min(total, config.MAX_PER_SECTION * len(sections)), len(sections))
    return {s: each + (i < extra) for i, s in enumerate(sections) if each + (i < extra)}


def _find_or_create_topic(ai, job, topic):
    with connect() as db:
        row = db.execute("SELECT id, explanation FROM topics WHERE key = ?", (topic_key(topic),)).fetchone()
    if row and row["explanation"] != UPLOAD_NOTE:
        return row["id"]               # already researched: use the saved facts
    sources = research_topic(ai, topic)
    job["message"] = "Writing the topic summary"
    if hasattr(ai, "summarise"):       # the "web" option has no AI to write a summary
        summary = ai.summarise(topic, sources)
    else:
        summary = summarise(ai, topic, sources)
    with connect() as db:
        if row:
            fill_topic(db, row["id"], summary, sources)
            return row["id"]
        return save_topic(db, topic, topic_key(topic), summary, sources)


def _make_section(ai, job, topic_id, topic, section, difficulty, count):
    name = SECTIONS[section]["name"]
    with connect() as db:
        info = db.execute("SELECT suitable FROM section_info WHERE topic_id = ? AND section = ?",
                          (topic_id, section)).fetchone()
        rows = db.execute("SELECT id, title, facts FROM sources WHERE topic_id = ? ORDER BY id",
                          (topic_id,)).fetchall()
        old = [json.loads(r["data"]) | {"question": r["question"], "section": r["section"]} for r in db.execute(
            "SELECT section, question, data FROM questions WHERE topic_id = ?", (topic_id,))]
    if not info["suitable"]:
        return
    sources = [{"title": r["title"], "facts": json.loads(r["facts"])} for r in rows]
    old_texts = [full_text(q) for q in old if q["section"] == section]

    try:
        job.update(stage="writing", message=f"Writing {name} questions")
        copied = hasattr(ai, "write_questions")      # "web" option: answers are copied from pages
        if copied:
            questions = ai.write_questions(topic, section, difficulty, count, sources, old)
        else:
            questions = write_questions(ai, topic, section, difficulty, count, sources, old_texts,
                                        examples=[q for q in old if q.get("uploaded") and q["section"] == section])
        # The "web" option removes its own repeats.
        unique = questions if copied else remove_duplicates(questions, old_texts)
        if copied:
            kept = unique              # there is no AI to solve them a second time
        else:
            job.update(stage="checking", message=f"Checking {name} answers")
            kept = check_questions(ai, section, unique) if unique else []
    except BadOutput as error:         # one bad section should not stop the others
        job["notes"].append(f"{name}: no questions were made. {error}")
        return

    with connect() as db:
        for q in kept:
            number = q.pop("source_number")
            source_id = rows[number - 1]["id"] if number else None    # 0 = built-in practice
            question, level = q.pop("question"), q.pop("difficulty")
            db.execute(
                "INSERT INTO questions (topic_id, source_id, section, difficulty, question, data)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (topic_id, source_id, section, level if copied or difficulty == "mixed" else difficulty,
                 question, json.dumps(q)),
            )
    if copied and len(kept) < count:
        job["notes"].append(f"{name}: made {len(kept)} of {count}, because the other ideas would repeat a question you already have.")
    removed_same = len(questions) - len(unique)
    disagreed = len(unique) - len(kept)
    if removed_same:
        job["notes"].append(f"{name}: {removed_same} repeated question(s) removed.")
    if disagreed:
        job["notes"].append(f"{name}: {disagreed} question(s) removed because two answers did not agree.")
