"""The study chat on the side: POST /api/chat answers with a stream of plain text."""
import json

from flask import Blueprint, Response, abort, g, jsonify

import config
from ai import chat
from database import connect
from pipeline.sections import public_data
from routes.challenges import CHALLENGES
from routes.code import only_our_own_page
from routes.payments import has_access
from routes.helpers import get_question, json_body

chat_routes = Blueprint("chat", __name__, url_prefix="/api/chat")
chat_routes.before_request(only_our_own_page)
KINDS = ("", "hint", "steps", "code", "error", "simple")


@chat_routes.get("")
def status():
    if config.SMART_AI_KEY:
        return jsonify(ai=True, model=config.SMART_AI_MODELS[0], smart=True)
    ready = chat.ollama_ready()
    if ready:
        chat.ollama_loaded()                 # opening the chat already starts the model
    return jsonify(ai=ready, model=config.CHAT_MODEL, smart=False)


@chat_routes.post("")
def talk():
    body = json_body()
    messages = body.get("messages")
    if (not isinstance(messages, list) or not messages or len(messages) > 60
            or not all(isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) for m in messages)):
        abort(400, "Type a question first.")
    messages = [{"role": m["role"], "content": m["content"][:12000 if config.SMART_AI_KEY else 3000]} for m in messages]
    if messages[-1]["role"] != "user" or not messages[-1]["content"].strip():
        abort(400, "Type a question first.")
    text = lambda name, most: str(body.get(name) or "")[:most]
    kind = body.get("kind") if body.get("kind") in KINDS else ""
    about = _about(body.get("question"), body.get("challenge"))
    return Response(chat.answer(messages, about, text("code", 6000), text("language", 10), text("problem", 1500), kind, has_access(g.user)), mimetype="text/plain")


def _about(question_id, challenge):
    """What the chat should know about the open question."""
    if isinstance(challenge, str) and challenge in CHALLENGES:
        c = CHALLENGES[challenge]
        return {"text": f"{c['title']}\n{c['story']}\nInput: {c['input']}\nOutput: {c['output']}\nExample input:\n{c['samples'][0]['input']}\nExample output:\n{c['samples'][0]['output']}",
                "hints": c["hints"], "steps": [*c["hints"], f"Check it with the example. The input {c['samples'][0]['input']!r} must give {c['samples'][0]['output']!r}."],
                "solution": c["c"]}
    if type(question_id) is not int:
        return None
    with connect() as db:
        row = get_question(db, question_id)
    data, section = json.loads(row["data"]), row["section"]
    shown = public_data(section, data)
    text = row["question"] + "".join(f"\n{k}: {v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}" for k, v in shown.items() if v)
    steps, solution = _explained(section, data, shown)
    return {"text": text, "hints": data.get("hints") or steps[:1], "steps": steps, "solution": solution, "code": data.get("code") or data.get("solution")}


def _explained(section, data, shown):
    """(steps, the complete answer as text) of a saved question."""
    if section == "mcq":
        right = data["correct_index"]
        steps = [f"“{shown['options'][right]}” is right. {data['option_reasons'][right]}"]
        steps += [f"“{o}” is wrong. {r}" for i, (o, r) in enumerate(zip(shown["options"], data["option_reasons"])) if i != right]
    elif section == "quantitative":
        steps = [f"Formula: {data['formula']}", *data["steps"], f"Final answer: {data['final_value']:g} {data['unit']}".strip()]
    elif section == "output":
        steps = [f"{t['line'].strip()} → {t['values']} {t['note']}".strip() for t in data["trace"]] + [f"So it prints:\n{data['answer']}", data["explanation"]]
    elif section == "coding":
        steps = [*data["hints"], data["explanation"], f"Solution:\n{data['solution']}", f"Time: {data['time_complexity']}"]
    elif section == "long":
        steps = [f"{p['heading']}: {p['text']}" for p in data["parts"]] + [f"Example: {data['example']}"]
    elif section == "assertion":
        steps = [f"Right option: {shown['options'][data['correct_index']]}", data["explanation"]]
    elif section == "truefalse":
        steps = [f"The statement is {'true' if data['correct'] else 'false'}.", data["explanation"]]
    else:
        steps = [str(data.get("answer", "")), str(data.get("explanation", ""))]
    steps = [s for s in steps if s.strip()]
    return steps, "\n".join(steps)
