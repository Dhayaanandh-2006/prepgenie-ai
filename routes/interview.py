"""The mock interview: five questions, and feedback after each answer."""
import json

from flask import Blueprint, Response, abort, g, jsonify, stream_with_context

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
    return jsonify([{"id": r["id"], "title": r["title"], "created_at": r["created_at"], "answered": len(json.loads(r["answers"])), "count": len(json.loads(r["questions"])), "score": _average(r), **_voice_numbers(r)} for r in rows])


@interview_routes.post("")
def start():
    body = json_body()
    kind, level, count, training = body.get("kind"), body.get("level", "medium"), body.get("count", interview.COUNT), body.get("training") is True
    if not isinstance(level, str) or level not in interview.LEVELS or type(count) is not int or count not in interview.COUNTS:
        abort(400, "Choose a level and the number of questions from the lists.")
    subject = body.get("subject", "any")
    if not isinstance(subject, str) or subject not in ("any", *interview.NAMES):
        abort(400, "Choose a subject from the list.")
    if kind not in ("hr", "technical", "full", "weak", "resume"):
        if not isinstance(kind, str) or kind not in COMPANIES:
            abort(404, "This interview does not exist.")
        if not has_access(g.user):
            abort(403, "The Companies section is paid. Open the Companies page to unlock it.")
    if kind == "resume":
        title, questions = "Resume interview", _from_resume(body.get("resume"), level, count)
    else:
        old = _last_ones()
        if kind == "weak":
            title, questions = "Weak answers interview", interview.weak_ones(old, count, has_access(g.user))
            if not questions:
                abort(400, "You have no weak answers yet. Answer some questions first, then come back.")
        else:
            title, questions = interview.choose(kind, level, count, subject, {q["question"] for asked, _ in old[:6] for q in asked})
    if training:                                         # with Genie Coach
        title = title.replace("interview", "training")
    with connect() as db:
        new = db.execute("INSERT INTO interviews (user_id, title, questions, answers, setup) VALUES (me(), ?, ?, '{}', ?)", (title, json.dumps(questions), json.dumps({"level": level, "training": training}))).lastrowid
    return show(new)


def _last_ones():
    """(questions, answers) of the last interviews, the newest first."""
    with connect() as db:
        rows = db.execute("SELECT questions, answers FROM interviews WHERE user_id = me() ORDER BY id DESC LIMIT 40").fetchall()
    return [(json.loads(r["questions"]), json.loads(r["answers"])) for r in rows]


def _from_resume(text, level, count):
    """Only the questions are saved, not the resume."""
    if not isinstance(text, str) or not 30 <= len(text.split()) or len(text) > 15_000:
        abort(400, "Paste the whole text of your resume: at least 30 words and at most 15 000 letters.")
    text = interview.without_contacts(text)
    first = interview.choose("hr")[1][0]
    return [first, *(interview.read_questions(chat.whole_answer(interview.resume_prompt(level, count - 1), text, quick=True), count - 1) or interview.simple_resume_questions(text, count - 1))]


@interview_routes.get("/<int:number>")
def show(number):
    with connect() as db:
        row = _own(db, number)
    answers = json.loads(row["answers"])
    # What a good answer contains is shown only after the student has answered.
    questions = [{"question": q["question"], "style": q["style"], "coach": interview.coach(q)} | (answers[str(i)] | {"guide": q["guide"]} if str(i) in answers else {}) for i, q in enumerate(json.loads(row["questions"]))]
    return jsonify(id=number, title=row["title"], questions=questions, score=_average(row))


@interview_routes.post("/<int:number>/answer")
def give_answer(number):
    body = json_body()
    text = body.get("answer")
    if not isinstance(text, str) or not text.strip():
        abort(400, "Type your answer first.")
    if len(text) > LONGEST:
        abort(400, f"The answer is too long. The limit is {LONGEST} letters.")
    speech, reply = _speech(body.get("speech")), body.get("reply")         # reply: what Gemini Live has already said to this answer
    if reply is not None and (not isinstance(reply, str) or len(reply) > 600):
        abort(400, "The reply is wrong.")
    with connect() as db:
        row = _own(db, number)
    questions, before = json.loads(row["questions"]), json.loads(row["answers"])
    place = whole_number(body.get("place"), 0, len(questions) - 1, "Question")
    q, follow = questions[place], body.get("follow") is True         # follow: the answer to the interviewer's second question
    if follow:
        if not before.get(str(place), {}).get("feedback", {}).get("next"):
            abort(400, "There is no second question here.")
        q = interview.follow_up(q, before[str(place)])
    earlier = [{"question": questions[int(i)]["question"], "answer": a["answer"]} for i, a in sorted(before.items(), key=lambda pair: int(pair[0])) if int(i) != place][-4:]
    upcoming = questions[place + 1]["question"] if follow and place + 1 < len(questions) else None
    rules = interview.prompt(q, bool(speech), json.loads(row["setup"]).get("level", "medium"), earlier, upcoming)
    enough = len(text.split()) >= (3 if speech else 8)   # no need to ask the AI about two words

    def save(feedback):
        feedback = interview.only_read(interview.honest(feedback, q, text), q, text)
        if reply is not None:
            feedback = feedback | {"say": "", "next": interview.question_in(reply)}
        if follow:                       # no third question: the next one of the list follows, in the words of the AI
            feedback = feedback | {"next": "", "bridge": feedback["next"] if upcoming else ""}
        with connect() as db:            # read again: another answer may have been saved while the AI was thinking
            answers, new = json.loads(_own(db, number)["answers"]), {"answer": text.strip(), "feedback": feedback} | ({"speech": speech} if speech else {})
            if follow:
                answers[str(place)]["more"] = new | {"question": q["question"]}
            else:
                answers[str(place)] = new
            db.execute("UPDATE interviews SET answers = ? WHERE id = ? AND user_id = me()", (json.dumps(answers), number))
        return show(number)

    def live():
        """Two lines: first what Genie says, as soon as it is known, then the whole interview with the points."""
        written, first, points = "", None, None
        for piece in chat.live_answer(rules, text) if enough else ():
            written += piece
            if not first and (first := interview.first_words(written)):
                yield json.dumps(first) + "\n"
            if not points and (points := interview.first_points(written)):
                points = interview.only_read(points, q, text)
                yield json.dumps({"points": points | (first or {})}) + "\n"
        yield json.dumps(save((interview.read_reply(written) or interview.simple_check(q, text)) | (first or {})).get_json()) + "\n"

    if body.get("live") is True:
        return Response(stream_with_context(live()), mimetype="application/x-ndjson")
    return save((interview.read_reply(chat.whole_answer(rules, text, quick=bool(speech))) if enough else None) or interview.simple_check(q, text))


@interview_routes.post("/<int:number>/example/<int:place>")
def example(number, place):
    """A whole answer that the student can read aloud. Only with the coach, and it is written once."""
    with connect() as db:
        row = _own(db, number)
    questions, setup = json.loads(row["questions"]), json.loads(row["setup"])
    if not setup.get("training") or place >= len(questions):
        abort(404, "There is no example here.")
    q = questions[place]
    if q.get("example", {}).get("by") != "ai":
        written = interview.FIRST_EXAMPLE if q["question"] == interview.HR[0][0] else chat.whole_answer(interview.example_prompt(q, setup.get("level", "medium")), q["question"], quick=True)
        q["example"] = interview.read_example(written, q)
        if q["style"] not in ("technical", "closing") and "[" not in q["example"]["text"]:       # the AI forgot to mark the facts: once more
            again = interview.read_example(chat.whole_answer(interview.example_prompt(q, setup.get("level", "medium")), q["question"], quick=True), q)
            q["example"] = again if again["by"] == "ai" else q["example"]
        with connect() as db:            # read again: the example of another question may have been saved in the meantime
            saved = json.loads(_own(db, number)["questions"])
            saved[place]["example"] = q["example"]
            db.execute("UPDATE interviews SET questions = ? WHERE id = ? AND user_id = me()", (json.dumps(saved), number))
    return jsonify(q["example"])


def _speech(value):
    """How the student spoke, measured by the browser: seconds and filler words. None for a typed answer."""
    if value is None:
        return None
    if not isinstance(value, dict):
        abort(400, "The voice details are wrong.")
    return {"seconds": whole_number(value.get("seconds"), 0, 3600, "Seconds"), "fillers": whole_number(value.get("fillers"), 0, 1000, "Filler words")}


def _own(db, number):
    return db.execute("SELECT * FROM interviews WHERE id = ? AND user_id = me()", (number,)).fetchone() or abort(404, "Interview not found.")


def _voice_numbers(row):
    """For the chart: words a minute and filler words a minute, or None for typed interviews."""
    spoken = [a for first in json.loads(row["answers"]).values() for a in (first, first.get("more")) if a and a.get("speech", {}).get("seconds", 0) >= 5]
    minutes = sum(a["speech"]["seconds"] for a in spoken) / 60
    return {"speed": round(sum(len(a["answer"].split()) for a in spoken) / minutes), "fillers": round(sum(a["speech"]["fillers"] for a in spoken) / minutes, 1)} if minutes else {"speed": None, "fillers": None}


def _average(row):
    scores = [a["feedback"]["score"] for a in json.loads(row["answers"]).values()]
    return round(sum(scores) / len(scores), 1) if scores else None
