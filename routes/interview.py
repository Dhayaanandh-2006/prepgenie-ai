"""The mock interview: five questions, and feedback after each answer."""
import json

from flask import Blueprint, abort, g, jsonify

from ai import chat
from database import connect
from pipeline import interview
from pipeline.companies import COMPANIES
from routes.code import only_our_own_page
from routes.helpers import json_body, whole_number
from routes.payments import has_access

interview_routes = Blueprint("interview", __name__, url_prefix="/api/interviews")
interview_routes.before_request(only_our_own_page)
LONGEST = 4000


@interview_routes.get("")
def old_ones():
    with connect() as db:
        rows = db.execute("SELECT * FROM interviews WHERE user_id = me() AND answers != '{}' ORDER BY id DESC LIMIT 20").fetchall()
    return jsonify([{"id": r["id"], "title": r["title"], "created_at": r["created_at"], "answered": len(json.loads(r["answers"])), "count": len(json.loads(r["questions"])), "score": _average(r)} for r in rows])


@interview_routes.post("")
def start():
    kind = json_body().get("kind")
    if kind not in ("hr", "technical"):
        if not isinstance(kind, str) or kind not in COMPANIES:
            abort(404, "This interview does not exist.")
        if not has_access(g.user):
            abort(403, "The Companies section is paid. Open the Companies page to unlock it.")
    title, questions = interview.choose(kind)
    if json_body().get("training") is True:              # with Genie Coach
        title = title.replace("interview", "training")
    with connect() as db:
        new = db.execute("INSERT INTO interviews (user_id, title, questions, answers) VALUES (me(), ?, ?, '{}')", (title, json.dumps(questions))).lastrowid
    return show(new)


@interview_routes.get("/<int:number>")
def show(number):
    with connect() as db:
        row = _own(db, number)
    answers = json.loads(row["answers"])
    # What a good answer contains is shown only after the student has answered.
    questions = [{"question": q["question"], "coach": interview.coach(q)} | (answers[str(i)] | {"guide": q["guide"]} if str(i) in answers else {}) for i, q in enumerate(json.loads(row["questions"]))]
    return jsonify(id=number, title=row["title"], questions=questions, score=_average(row))


@interview_routes.post("/<int:number>/answer")
def give_answer(number):
    body = json_body()
    text = body.get("answer")
    if not isinstance(text, str) or not text.strip():
        abort(400, "Type your answer first.")
    if len(text) > LONGEST:
        abort(400, f"The answer is too long. The limit is {LONGEST} letters.")
    speech = _speech(body.get("speech"))
    with connect() as db:
        row = _own(db, number)
    questions, before = json.loads(row["questions"]), json.loads(row["answers"])
    place = whole_number(body.get("place"), 0, len(questions) - 1, "Question")
    q, follow = questions[place], body.get("follow") is True         # follow: the answer to the interviewer's second question
    if follow:
        if not before.get(str(place), {}).get("feedback", {}).get("next"):
            abort(400, "There is no second question here.")
        q = interview.follow_up(q, before[str(place)])
    enough = len(text.split()) >= 8                      # no need to ask the AI about three words
    feedback = (interview.read_reply(chat.whole_answer(interview.prompt(q, spoken=bool(speech)), text, quick=bool(speech))) if enough else None) or interview.simple_check(q, text)
    with connect() as db:                                # read again: another answer may have been saved while the AI was thinking
        answers, new = json.loads(_own(db, number)["answers"]), {"answer": text.strip(), "feedback": feedback} | ({"speech": speech} if speech else {})
        if follow:
            answers[str(place)]["more"] = new | {"question": q["question"]}
        else:
            answers[str(place)] = new
        db.execute("UPDATE interviews SET answers = ? WHERE id = ? AND user_id = me()", (json.dumps(answers), number))
    return show(number)


def _speech(value):
    """How the student spoke, measured by the browser: seconds and filler words. None for a typed answer."""
    if value is None:
        return None
    if not isinstance(value, dict):
        abort(400, "The voice details are wrong.")
    return {"seconds": whole_number(value.get("seconds"), 0, 3600, "Seconds"), "fillers": whole_number(value.get("fillers"), 0, 1000, "Filler words")}


def _own(db, number):
    return db.execute("SELECT * FROM interviews WHERE id = ? AND user_id = me()", (number,)).fetchone() or abort(404, "Interview not found.")


def _average(row):
    scores = [a["feedback"]["score"] for a in json.loads(row["answers"]).values()]
    return round(sum(scores) / len(scores), 1) if scores else None
