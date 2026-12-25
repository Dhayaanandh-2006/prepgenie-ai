"""Steps 2 and 3: collect facts from the web, then write a short topic summary."""
import json

from ai.errors import AIError
from ai.json_tools import BOOLEAN, TEXT, ask_with_retry, list_of, obj, one_of, wrap_web_data
from pipeline.sections import SECTIONS

UPLOAD_NOTE = "This topic holds the questions you uploaded."

SUMMARY_SCHEMA = obj(
    explanation=TEXT,
    formulas=list_of(obj(formula=TEXT, meaning=TEXT)),
    key_points=list_of(TEXT),
    sections=list_of(obj(section=one_of(*SECTIONS), suitable=BOOLEAN, reason=TEXT)),
)


def facts_as_text(sources):
    """Numbered sources, so each question can say which source it came from."""
    lines = []
    for number, source in enumerate(sources, start=1):
        lines.append(f"Source {number}: {source['title']}")
        lines.extend(f"- {fact}" for fact in source["facts"])
    return wrap_web_data("\n".join(lines))


def research_topic(ai, topic):
    sources = ai.research(topic)
    # Only normal web links may be saved (never "javascript:" links).
    sources = [s for s in sources if s["url"].startswith(("https://", "http://"))]
    if not sources and not hasattr(ai, "write_questions"):   # the "web" option checks this itself
        raise AIError("No reliable pages were found for this topic. Check the spelling or be more specific.")
    return sources


def summarise(ai, topic, sources):
    section_list = "\n".join(f"- {key}: {s['name']}" for key, s in SECTIONS.items())
    prompt = (
        f"Topic: {topic!r}\nFacts found on the web:\n{facts_as_text(sources)}\n\n"
        "1. explanation: explain the topic to a beginner in 4 to 6 short sentences.\n"
        "2. formulas: the main formulas and what each symbol means. Leave empty if there are none.\n"
        "3. key_points: 4 to 7 points worth remembering.\n"
        "4. sections: for each question section below, say if good questions about this topic are "
        "possible, with a one-sentence reason. Do not force it. For example, code sections do not "
        f"suit most physics topics, and quantitative does not suit pure theory.\n{section_list}"
    )
    summary = ask_with_retry(ai, prompt, SUMMARY_SCHEMA, "Topic summary")
    # If the AI forgot a section, treat it as suitable; bad questions are still checked later.
    summary["sections"] = {s["section"]: s for s in summary["sections"]}
    return summary


def fill_topic(db, topic_id, summary, sources):
    """A topic that began with uploaded questions gets its summary and sources."""
    db.execute("UPDATE topics SET explanation = ?, formulas = ?, key_points = ? WHERE id = ?",
               (summary["explanation"], json.dumps(summary["formulas"]), json.dumps(summary["key_points"]), topic_id))
    _save_sources(db, topic_id, sources)


def _save_sources(db, topic_id, sources):
    for source in sources:
        db.execute("INSERT INTO sources (topic_id, title, url, facts) VALUES (?, ?, ?, ?)",
                   (topic_id, source["title"], source["url"], json.dumps(source["facts"])))


def save_topic(db, name, key, summary, sources):
    topic_id = db.execute(
        "INSERT INTO topics (name, key, explanation, formulas, key_points) VALUES (?, ?, ?, ?, ?)",
        (name, key, summary["explanation"], json.dumps(summary["formulas"]),
         json.dumps(summary["key_points"])),
    ).lastrowid
    _save_sources(db, topic_id, sources)
    for section in SECTIONS:
        info = summary["sections"].get(section, {"suitable": True, "reason": ""})
        db.execute("INSERT INTO section_info VALUES (?, ?, ?, ?)",
                   (topic_id, section, info["suitable"], info["reason"]))
    return topic_id
