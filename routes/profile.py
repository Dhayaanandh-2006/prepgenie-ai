"""The profile page: a person can fill in and change only the own details."""
import time

from flask import Blueprint, abort, g, jsonify, render_template, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import connect
from routes.accounts import MIN_PASSWORD, plain_phone, session_mark, short_text
from routes.helpers import json_body, whole_number
from routes.payments import has_access

profile_routes = Blueprint("profile", __name__)
BRANCHES = {"cse": "Computer Science", "it": "Information Technology", "ai": "AI and Data Science", "ece": "Electronics and Communication", "eee": "Electrical and Electronics",
            "eie": "Electronics and Instrumentation", "mech": "Mechanical", "civil": "Civil", "mca": "MCA", "bsc": "BSc or BCA", "other": "Another branch"}
COLOURS = ("blue", "purple", "pink", "orange", "green", "grey")


@profile_routes.get("/profile")
def page():
    with connect() as db:
        count = db.execute("""SELECT (SELECT COUNT(*) FROM attempts WHERE user_id = me()) AS answers, (SELECT COALESCE(SUM(correct), 0) FROM attempts WHERE user_id = me()) AS correct,
                              (SELECT COUNT(*) FROM mocks WHERE user_id = me() AND submitted_at IS NOT NULL) AS tests,
                              (SELECT COUNT(*) FROM daily WHERE user_id = me() AND finished_at IS NOT NULL) AS days""").fetchone()
    until = g.user["companies_until"] or 0
    return render_template("profile.html", branches=BRANCHES, colours=COLOURS, count=count, open=has_access(g.user), until=until if until > time.time() else None)


@profile_routes.post("/api/profile")
def save():
    body = json_body()
    name, phone, college, goal = (" ".join(short_text(body, field).split()) for field in ("name", "phone", "college", "goal"))
    if not 2 <= len(name) <= 80:
        abort(400, "Type your name.")
    number = plain_phone(phone)
    if phone and (len(number) != 10 or number[0] not in "6789"):
        abort(400, "Type a mobile number with 10 digits, or leave it empty.")
    branch, batch, colour = short_text(body, "branch"), body.get("batch"), short_text(body, "colour")
    if branch and branch not in BRANCHES:
        abort(400, "Choose a branch from the list.")
    if batch not in (None, ""):
        whole_number(batch, 1990, 2040, "Year you finish")
    with connect() as db:
        if number and db.execute("SELECT 1 FROM users WHERE phone = ? AND id != me()", (number,)).fetchone():
            abort(409, "This phone number belongs to another account.")
        db.execute("UPDATE users SET name = ?, phone = ?, college = ?, branch = ?, batch = ?, goal = ?, colour = ? WHERE id = me()",
                   (name, number or None, college[:120] or None, branch or None, batch or None, goal[:120] or None, colour if colour in COLOURS else COLOURS[0]))
    return jsonify(ok=True)


@profile_routes.post("/api/profile/password")
def change_password():
    body = json_body()
    old, new = short_text(body, "old"), short_text(body, "new")
    if len(new) < MIN_PASSWORD:
        abort(400, f"The new password needs at least {MIN_PASSWORD} letters or numbers.")
    with connect() as db:
        if not check_password_hash(db.execute("SELECT password FROM users WHERE id = me()").fetchone()["password"], old):
            abort(400, "Your old password is wrong.")
        fresh = generate_password_hash(new)
        db.execute("UPDATE users SET password = ? WHERE id = me()", (fresh,))
    session["mark"] = session_mark(fresh)        # this browser stays logged in, all others must log in again
    return jsonify(ok=True)
