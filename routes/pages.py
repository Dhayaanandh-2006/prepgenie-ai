"""The HTML pages. They are almost empty; JavaScript fills them using the /api routes."""
from flask import Blueprint, abort, redirect, render_template, request

import config
from database import connect
from pipeline.companies import COMPANIES, company_questions
from pipeline.sections import SECTIONS

page_routes = Blueprint("pages", __name__)


@page_routes.app_context_processor
def shared_values():
    """Values that every template can use. Never put secrets here."""
    return {"sections": {key: s["name"] for key, s in SECTIONS.items()},
            "ai_name": {"claude": "Claude", "web": "Web search (no AI)"}.get(config.AI_PROVIDER, "Ollama (free)")}


@page_routes.get("/")
def home():
    return render_template("home.html", provider=config.AI_PROVIDER,
                           max_total=config.MAX_QUESTIONS_PER_REQUEST,
                           max_each=config.MAX_PER_SECTION, max_topic=config.MAX_TOPIC_LENGTH)


@page_routes.get("/topic/<int:topic_id>")
def topic(topic_id):
    return render_template("topic.html", topic=_topic_or_404(topic_id))


@page_routes.get("/export/<int:topic_id>")
def export(topic_id):
    return render_template("export.html", topic=_topic_or_404(topic_id))


@page_routes.get("/mock")
def mock():
    return render_template("mock.html")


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
    return render_template("companies.html", companies=COMPANIES, chosen=chosen, company=company, count=len(company_questions(chosen)))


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
    return render_template("usage.html")


def _topic_or_404(topic_id):
    with connect() as db:
        row = db.execute("SELECT id, name FROM topics WHERE id = ?", (topic_id,)).fetchone()
    return row or abort(404, "This topic does not exist.")
