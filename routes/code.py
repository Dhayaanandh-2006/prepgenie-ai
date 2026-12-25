"""Running the student's program: /api/run and /api/questions/<id>/check."""
import json
from urllib.parse import urlsplit

from flask import Blueprint, abort, jsonify, request

from database import connect
from pipeline.run_code import LANGUAGES, check_function, run_code
from routes.helpers import get_question, json_body

code_routes = Blueprint("code", __name__, url_prefix="/api")


@code_routes.before_request
def only_our_own_page():
    """Another website must never be able to start a program here."""
    host = urlsplit("//" + request.host).hostname
    origin = request.headers.get("Origin")
    if host not in ("localhost", "127.0.0.1") or (origin and origin != request.host_url.rstrip("/")):
        abort(403, "Programs can only be started from this website.")


def program_text(body):
    code = _text(body, "code", 30_000)
    if not code.strip():
        abort(400, "Type some code first.")
    return code


def _text(body, name, most):
    value = body.get(name, "")
    if not isinstance(value, str) or len(value) > most:
        abort(400, f"{name} must be a text with at most {most} letters.")
    return value


@code_routes.post("/run")
def run():
    body = json_body()
    if body.get("language") not in tuple(LANGUAGES):
        abort(400, "Choose C, C++, Python or Java.")
    return jsonify(run_code(body["language"], program_text(body), _text(body, "input", 20_000)))


@code_routes.post("/questions/<int:question_id>/check")
def check(question_id):
    code = _text(json_body(), "code", 30_000)
    with connect() as db:
        row = get_question(db, question_id)
    data = json.loads(row["data"])
    if row["section"] != "coding" or not data.get("examples"):
        abort(400, "This question has no examples to check.")
    return jsonify(check_function(code, data["solution"], data["examples"]))
