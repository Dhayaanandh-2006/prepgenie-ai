"""Coding challenges on the Compiler page: the list, one challenge, and checking a program with the test cases."""
import json
from pathlib import Path

from flask import Blueprint, abort, jsonify

from pipeline.run_code import LANGUAGES, run_tests
from routes.code import only_our_own_page, program_text
from routes.helpers import json_body

challenge_routes = Blueprint("challenges", __name__, url_prefix="/api/challenges")
challenge_routes.before_request(only_our_own_page)

# Each challenge: id, title, level, minutes, story, input, output, limits, samples, hidden, hints, python, c
CHALLENGES = {c["id"]: c for c in json.loads((Path(__file__).parent.parent / "pipeline" / "challenges.json").read_text(encoding="utf-8"))}


def get_challenge(name):
    return CHALLENGES.get(name) or abort(404, "This challenge does not exist.")


@challenge_routes.get("")
def all_challenges():
    return jsonify([{"number": n} | {k: c[k] for k in ("id", "title", "level", "minutes")} for n, c in enumerate(CHALLENGES.values(), 1)])


@challenge_routes.get("/<name>")
def one(name):
    c = get_challenge(name)                  # solutions and hidden tests stay on the server
    return jsonify({k: v for k, v in c.items() if k not in ("hidden", "python", "c")} | {"hidden_count": len(c["hidden"])})


@challenge_routes.get("/<name>/solution")
def solution(name):
    return jsonify({k: get_challenge(name)[k] for k in ("c", "python")})


@challenge_routes.post("/<name>/check")
def check(name):
    challenge, body = get_challenge(name), json_body()
    if body.get("language") not in tuple(LANGUAGES):
        abort(400, "Choose C, C++, Python or Java.")
    tests = challenge["samples"] + challenge["hidden"]
    result = run_tests(body["language"], program_text(body), tests)
    shown = []
    for number, (test, ran) in enumerate(zip(tests, result["tests"])):
        why = "" if ran["ok"] else "too slow" if ran["seconds"] >= 4 else "crashed" if ran["error"] else "wrong output"
        row = {"ok": ran["ok"], "why": why, "hidden": number >= len(challenge["samples"])}
        if not row["hidden"]:                # a hidden test only says passed or failed
            row |= {"input": test["input"], "wanted": test["output"], "got": ran["output"], "error": ran["error"], "tip": ran["tip"], "line": ran["line"]}
        shown.append(row)
    return jsonify({k: result[k] for k in ("stage", "ok", "error", "line", "tip")} | {"tests": shown, "total": len(tests)})
