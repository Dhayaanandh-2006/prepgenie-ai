"""The Tools pages, the coding tracker and the interview experiences of students."""
from datetime import date

from flask import Blueprint, abort, g, jsonify, render_template, request

from database import connect
from pipeline import tools
from pipeline.companies import COMPANIES
from routes.accounts import short_text
from routes.helpers import json_body, whole_number

tool_routes = Blueprint("tools", __name__)
RESULTS = ("Selected", "Not selected", "Waiting for the result")
MOST_WAITING = 3                         # experiences of one person that the admin has not read yet


@tool_routes.get("/tools")
def hub():
    return render_template("tools.html", tools=tools.TOOLS, groups=list(dict.fromkeys(t[3] for t in tools.TOOLS)))


@tool_routes.get("/tools/<any(gd, intro, star, words, emails, jobs, cgpa):name>")
def tool(name):
    title, text = next((t[1], t[2]) for t in tools.TOOLS if t[0] == "/tools/" + name)
    return render_template("tool.html", name=name, title=title, text=text, gd=tools.GD, words=sorted(tools.WORDS.items()), emails=tools.EMAILS, links=tools.LINKS)


@tool_routes.get("/tools/dsa")
def tracker():
    with connect() as db:
        done = {r["problem"] for r in db.execute("SELECT problem FROM tracker WHERE user_id = me()")}
    return render_template("dsa.html", topics=tools.PROBLEMS, done=done, total=len(tools.SLUGS))


@tool_routes.post("/api/tracker")
def tick():
    body = json_body()
    problem = short_text(body, "problem")
    if problem not in tools.SLUGS:
        abort(404, "This problem is not on the list.")
    with connect() as db:
        if body.get("done"):
            db.execute("INSERT OR IGNORE INTO tracker (user_id, problem) VALUES (me(), ?)", (problem,))
        else:
            db.execute("DELETE FROM tracker WHERE user_id = me() AND problem = ?", (problem,))
    return jsonify(ok=True)


@tool_routes.get("/experiences")
def experiences():
    company = request.args.get("company", "")[:60]
    with connect() as db:                # the name of the writer is never shown to other students
        shown = db.execute("SELECT id, company, role, year, result, rounds, tips FROM experiences WHERE shown = 1 AND (? = '' OR company = ?) ORDER BY id DESC LIMIT 100", (company, company)).fetchall()
        names = [r["company"] for r in db.execute("SELECT DISTINCT company FROM experiences WHERE shown = 1 ORDER BY company")]
        mine = db.execute("SELECT company, role, shown FROM experiences WHERE user_id = me() ORDER BY id DESC").fetchall()
    return render_template("experiences.html", shown=shown, names=names, company=company, mine=mine, results=RESULTS, known=[c["name"] for c in COMPANIES.values()], year=date.today().year)


@tool_routes.post("/api/experiences")
def share():
    body = json_body()
    company, role = (" ".join(short_text(body, field).split())[:60] for field in ("company", "role"))
    rounds, tips = (body.get(field).strip() if isinstance(body.get(field), str) else "" for field in ("rounds", "tips"))
    if not company or not role:
        abort(400, "Type the company and the role.")
    if not 80 <= len(rounds) <= 4000 or len(tips) > 1500:
        abort(400, "Describe the rounds with 80 to 4000 letters. The tips can have up to 1500.")
    if body.get("result") not in RESULTS:
        abort(400, "Choose the result.")
    year = whole_number(body.get("year"), 2015, date.today().year + 1, "Year")
    with connect() as db:
        if db.execute("SELECT COUNT(*) FROM experiences WHERE user_id = me() AND shown = 0").fetchone()[0] >= MOST_WAITING:
            abort(429, "The admin must first read your last ones. Please wait.")
        db.execute("INSERT INTO experiences (user_id, company, role, year, result, rounds, tips, shown) VALUES (me(), ?, ?, ?, ?, ?, ?, ?)", (company, role, year, body["result"], rounds, tips, g.user["is_owner"]))
    return jsonify(ok=True)
