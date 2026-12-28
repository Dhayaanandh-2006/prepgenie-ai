"""The HTML pages. They are almost empty; JavaScript fills them using the /api routes."""
import math
import time

from flask import Blueprint, Response, abort, g, redirect, render_template, request

import config
from ai import live_voice, voice
from database import connect
from pipeline import interview as interviews
from pipeline.companies import COMPANIES, company_questions, count_questions, free_samples
from pipeline.past_types import REPORTS
from pipeline.sections import EASY_NAMES, SECTIONS
from pipeline.pdf import make_pdf, read_blocks
from pipeline.sheets import sheets
from routes.challenges import CHALLENGES
from routes.helpers import json_body
from routes.payments import check_payments, has_access, ready

page_routes = Blueprint("pages", __name__)


@page_routes.app_context_processor
def shared_values():
    """Values that every template can use. Never put secrets here."""
    return {"sections": {key: s["name"] for key, s in SECTIONS.items()},
            "ai_name": {"claude": "Claude", "web": "Web search (no AI)"}.get(config.AI_PROVIDER, "Ollama (free)")}


@page_routes.get("/")
def home():
    if not g.user:
        return render_template("landing.html", **_offer())
    return render_template("home.html", provider=config.AI_PROVIDER,
                           max_total=config.MAX_QUESTIONS_PER_REQUEST,
                           max_each=config.MAX_PER_SECTION, kinds=EASY_NAMES, max_topic=config.MAX_TOPIC_LENGTH)


def _offer():
    return {"companies": COMPANIES, "count": count_questions(), "problems": len(CHALLENGES), "samples": free_samples(), "price": config.COMPANIES_PRICE, "days": config.COMPANIES_DAYS, "ready": ready()}


@page_routes.get("/sheets")
def formula_sheets():
    return render_template("sheets.html", sheets=sheets())


@page_routes.get("/resume")
def resume():
    return render_template("resume.html")


@page_routes.get("/topic/<int:topic_id>")
def topic(topic_id):
    return render_template("topic.html", topic=_topic_or_404(topic_id))


@page_routes.get("/export/<int:topic_id>")
def export(topic_id):
    return render_template("export.html", topic=_topic_or_404(topic_id))


@page_routes.post("/api/pdf")
def pdf():
    """The page sends the text that the student already sees, so nothing that is locked can get into the file."""
    request.max_content_length = 2_000_000           # a long question paper with all answers
    body = json_body()
    title, blocks = body.get("title"), read_blocks(body.get("blocks"))
    if not isinstance(title, str) or not 0 < len(title.strip()) <= 150 or not blocks:
        abort(400, "There is nothing to put into the PDF.")
    return Response(make_pdf(" ".join(title.split()), blocks), mimetype="application/pdf", headers={"Content-Disposition": "attachment; filename=prepgenie.pdf"})


@page_routes.get("/mock")
def mock():
    return render_template("mock.html", companies=COMPANIES, open=has_access(g.user))


@page_routes.get("/report/<int:mock_id>")
def report(mock_id):
    return render_template("report.html", mock_id=mock_id)


@page_routes.get("/plan")
def plan():
    return render_template("plan.html")


@page_routes.get("/daily")
def daily():
    return render_template("daily.html")


@page_routes.get("/interview")
def interview():
    return render_template("interview.html", companies=COMPANIES, open=has_access(g.user), smart=bool(config.SMART_AI_KEY))


@page_routes.get("/ai-interview")
def ai_interview():
    if not live_voice.ready():           # loading the own voice makes a small laptop slow
        voice.warm_up()
    return render_template("ai_interview.html", counts=interviews.COUNTS, subjects=interviews.NAMES, companies=COMPANIES, open=has_access(g.user), smart=bool(config.SMART_AI_KEY))


@page_routes.get("/eligibility")
def eligibility():
    return render_template("eligibility.html")


@page_routes.get("/code")
def code():
    # ?list=2 shows only the questions of the second company, without its name
    chosen, lists = request.args.get("list", 0, type=int), [c["challenges"] for c in COMPANIES.values()]
    known = 0 < chosen <= len(lists)
    return render_template("code.html", chosen=chosen if known else "", ids=lists[chosen - 1] if known else [])


@page_routes.get("/companies")
@page_routes.get("/companies/<chosen>")
def companies(chosen="soliton"):
    company = COMPANIES.get(chosen) or abort(404, "This company is not on the list yet.")
    if not has_access(g.user):
        check_payments()                     # perhaps the payment has just arrived
    if not has_access(g.user):
        return render_template("locked.html", **_offer())
    left = None if g.user["is_owner"] else math.ceil((g.user["companies_until"] - time.time()) / 86400)
    return render_template("companies.html", past=REPORTS.get(chosen), left=left, price=config.COMPANIES_PRICE, days=config.COMPANIES_DAYS, companies=COMPANIES, chosen=chosen, company=company, count=len(company_questions(chosen)))


@page_routes.get("/soliton")
def soliton():
    return redirect("/companies/soliton")


@page_routes.get("/upload")
def upload():
    return render_template("upload.html")


@page_routes.get("/progress")
def progress():
    return render_template("progress.html")


@page_routes.get("/weak-topics")
def weak_topics():
    return render_template("weak.html")


@page_routes.get("/usage")
def usage():
    if not g.user["is_owner"]:
        abort(404)                               # only for the admin
    return render_template("usage.html")


def _topic_or_404(topic_id):
    with connect() as db:
        row = db.execute("SELECT id, name FROM topics WHERE id = ? AND may_see(key)", (topic_id,)).fetchone()
    return row or abort(404, "This topic does not exist.")
