"""The admin area. For everybody else these pages do not exist."""
import time
from datetime import datetime, timedelta, timezone

from flask import Blueprint, abort, g, jsonify, render_template

import mailer
from database import connect
from routes.helpers import json_body
from routes.profile import BRANCHES

admin_routes = Blueprint("admin", __name__, url_prefix="/admin")
INDIA = timezone(timedelta(hours=5, minutes=30))
PEOPLE = """SELECT u.id, u.name, u.email, u.phone, u.college, u.branch, u.batch, u.colour, u.photo, u.logins, u.companies_until, u.seen_until,
                   CAST(strftime('%s', u.created_at) AS INTEGER) AS joined, CAST(strftime('%s', u.last_login) AS INTEGER) AS login,
                   (SELECT COUNT(*) FROM attempts WHERE user_id = u.id) AS answers,
                   (SELECT COALESCE(SUM(amount), 0) / 100 FROM payments WHERE user_id = u.id AND status = 'paid') AS paid
            FROM users u WHERE u.is_owner = 0 ORDER BY COALESCE(u.seen_until, 0) DESC, u.id DESC"""


@admin_routes.before_request
def only_the_admin():
    if not g.user["is_owner"]:
        abort(404)


@admin_routes.app_template_filter("day")
def day(seconds, clock=True):
    return datetime.fromtimestamp(seconds, INDIA).strftime("%d %b %Y, %I:%M %p" if clock else "%d %b %Y") if seconds else "Never"


@admin_routes.get("")
@admin_routes.get("/<any(students, subscriptions, payments, experiences):view>")
def show(view="overview"):
    now = time.time()
    midnight = datetime.now(INDIA).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    with connect() as db:
        people = [dict(p) | {"online": (p["seen_until"] or 0) > now, "active": min(now, p["seen_until"] or p["login"] or 0), "open": (p["companies_until"] or 0) > now,
                             "left": max(0, -int((now - (p["companies_until"] or 0)) // 86400)), "branch": BRANCHES.get(p["branch"], "")} for p in db.execute(PEOPLE)]
        payments = db.execute("SELECT p.*, u.name, u.email, u.colour, u.photo FROM payments p JOIN users u ON u.id = p.user_id ORDER BY p.id DESC LIMIT 500").fetchall()
        stories = db.execute("SELECT e.*, u.name, u.email, u.colour FROM experiences e JOIN users u ON u.id = e.user_id ORDER BY e.shown, e.id DESC LIMIT 200").fetchall()
        money = db.execute("SELECT COALESCE(SUM(amount), 0) / 100 FROM payments WHERE status = 'paid'").fetchone()[0]
    subscribed = sorted((p for p in people if p["open"]), key=lambda p: p["companies_until"])
    cards = [("Students", len(people), "students"), ("Online now", sum(p["online"] for p in people), "students"), ("Logged in today", sum((p["login"] or 0) >= midnight for p in people), "students"),
             ("New this week", sum(p["joined"] > now - 7 * 86400 for p in people), "students"), ("Subscribed now", len(subscribed), "subscriptions"), ("Money received", f"₹{money}", "payments")]
    return render_template("admin.html", view=view, cards=cards, people=people, subscribed=subscribed, ended=[p for p in people if p["companies_until"] and not p["open"]], payments=payments, stories=stories, waiting=sum(not s["shown"] for s in stories), codes=mailer.ready())


@admin_routes.post("/experiences/<int:number>")
def decide(number):
    action = json_body().get("action")
    if action not in ("show", "delete"):
        abort(400, "Choose show or delete.")
    with connect() as db:
        db.execute("UPDATE experiences SET shown = 1 WHERE id = ?" if action == "show" else "DELETE FROM experiences WHERE id = ?", (number,))
    return jsonify(ok=True)
