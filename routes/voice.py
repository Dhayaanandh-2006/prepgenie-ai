"""Genie's voice and ears for the AI interview (ai/voice.py). Sounds are never saved."""
import json

from flask import Blueprint, Response, abort, g, jsonify, request

from ai import live_voice, voice
from database import connect
from routes.code import only_our_own_page
from routes.helpers import json_body, whole_number

voice_routes = Blueprint("voice", __name__, url_prefix="/api/voice")
voice_routes.before_request(only_our_own_page)
MOST_SECONDS = 20                        # the page sends the answer in short pieces


@voice_routes.before_request
def only_if_installed():
    if request.endpoint not in ("voice.status", "voice.live") and not voice.ready():
        abort(503, "Genie's own voice is not installed.")


@voice_routes.get("/status")
def status():
    return jsonify(voice.status() | {"live": live_voice.ready(), "live_voices": {key: name for key, (_, name) in live_voice.VOICES.items()}})


@voice_routes.post("/live")
def live():
    """A pass for one conversation with Gemini Live."""
    body = json_body()
    speaker, manner = body.get("speaker"), body.get("manner")
    if not isinstance(speaker, str) or speaker not in live_voice.VOICES or not isinstance(manner, str) or manner not in live_voice.MANNERS:
        abort(400, "This voice does not exist.")
    speed = whole_number(body.get("speed"), 70, 130, "Speed")
    first_name = "".join(c for c in g.user["name"].split(" ")[0] if c.isalpha())[:30]
    return jsonify((live_voice.ready() and live_voice.ticket(speaker, manner, first_name, speed)) or abort(503, "The live voice does not answer."))


@voice_routes.post("/speak")
def speak():
    body = json_body()
    text, speaker = body.get("text"), body.get("speaker")
    if not isinstance(text, str) or not 0 < len(text.strip()) <= voice.LONGEST or not isinstance(speaker, str) or speaker not in voice.SPEAKERS:
        abort(400, "This cannot be spoken.")
    speed = whole_number(body.get("speed"), 70, 130, "Speed") / 100
    return Response(voice.speak(" ".join(text.split()), speaker, speed), mimetype="audio/wav")


@voice_routes.post("/listen")
def listen_only():                       # the speaking test
    return jsonify(text=voice.listen(_sound(), ""))


@voice_routes.post("/listen/<int:interview>/<int:place>")
def listen(interview, place):
    data = _sound()
    with connect() as db:
        row = db.execute("SELECT questions FROM interviews WHERE id = ? AND user_id = me()", (interview,)).fetchone() or abort(404, "Interview not found.")
    questions = json.loads(row["questions"])
    if place >= len(questions):
        abort(404, "Question not found.")
    q = questions[place]
    return jsonify(text=voice.listen(data, " ".join([q["question"], *q["guide"].split()[:60]])))


def _sound():
    if request.mimetype != "application/octet-stream":       # another website cannot send this kind without asking first
        abort(415, "Send the sound as numbers.")
    request.max_content_length = MOST_SECONDS * voice.RATE * 2
    data = request.get_data()
    if len(data) % 2 or len(data) < voice.RATE // 5:
        abort(400, "This sound is too short.")
    return data
