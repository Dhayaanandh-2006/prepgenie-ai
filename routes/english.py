"""Speed maths, English practice, writing tasks and the speaking test."""
from flask import Blueprint, abort, jsonify, render_template

import config
from ai import chat, live_voice, voice
from pipeline import english, tools
from routes.code import only_our_own_page
from routes.helpers import json_body

english_routes = Blueprint("english", __name__)


@english_routes.get("/tools/<any(speed, english, writing, speaking):name>")
def drill(name):
    if name == "speaking" and not live_voice.ready():
        voice.warm_up()
    title, text = next((t[1], t[2]) for t in tools.TOOLS if t[0] == "/tools/" + name)
    data = {"english": english.practice, "speaking": lambda: {"read": english.READ_ALOUD, "repeat": english.REPEAT, "topics": english.TOPICS},
            "writing": lambda: {key: dict(zip(("kind", "title", "task", "least", "most", "minutes"), row)) for key, row in english.WRITING.items()}}.get(name, dict)()
    return render_template("drill.html", name=name, title=title, text=text, data=data, smart=bool(config.SMART_AI_KEY))


@english_routes.post("/api/writing/check")
def check_writing():
    only_our_own_page()
    body = json_body()
    key, text = body.get("task"), body.get("text")
    if not isinstance(key, str) or key not in english.WRITING:
        abort(404, "This task does not exist.")
    if not isinstance(text, str) or len(text.split()) < 10 or len(text) > 4000:
        abort(400, "Write at least 10 words and at most 4000 letters.")
    return jsonify(english.read_check(chat.whole_answer(english.writing_prompt(key), text, quick=True), key, text) or english.simple_check(key, text))
