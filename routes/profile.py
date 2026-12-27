"""The profile page: a person can fill in and change only the own details."""
import base64
import binascii
import time
from datetime import datetime, timezone

from flask import Blueprint, Response, abort, g, jsonify, render_template, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import connect
from routes.accounts import MIN_PASSWORD, plain_phone, session_mark, short_text
from routes.helpers import json_body, whole_number
from routes.payments import has_access

profile_routes = Blueprint("profile", __name__)
BRANCHES = {"cse": "Computer Science", "it": "Information Technology", "ai": "AI and Data Science", "ece": "Electronics and Communication", "eee": "Electrical and Electronics",
            "eie": "Electronics and Instrumentation", "mech": "Mechanical", "civil": "Civil", "mca": "MCA", "bsc": "BSc or BCA", "other": "Another branch"}
MOST_BYTES = 100_000                         # for a picture. The browser makes it small before it sends it
COLOURS = ("blue", "purple", "pink", "orange", "green", "grey")


@profile_routes.get("/profile")
def page():
    with connect() as db:
        count = db.execute("""SELECT (SELECT COUNT(*) FROM attempts WHERE user_id = me()) AS answers, (SELECT COALESCE(SUM(correct), 0) FROM attempts WHERE user_id = me()) AS correct,
                              (SELECT COUNT(*) FROM mocks WHERE user_id = me() AND submitted_at IS NOT NULL) AS tests,
                              (SELECT COUNT(*) FROM daily WHERE user_id = me() AND finished_at IS NOT NULL) AS days""").fetchone()
    until = g.user["companies_until"] or 0
    return render_template("profile.html", branches=BRANCHES, colours=COLOURS, count=count, open=has_access(g.user), until=until if until > time.time() else None,
                           today=time.time(), joined=ago(g.user["created_at"]), has_password=has_password(g.user["password"]))


def has_password(password_hash):
    """Accounts made with Google have no password until the person sets one."""
    return not password_hash.startswith("!")


def ago(utc):
    """2026-01-31 14:05:00 becomes "2 months ago"."""
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(utc).replace(tzinfo=timezone.utc)).days
    for size, word in ((365, "year"), (30, "month"), (7, "week"), (1, "day")):
        if days >= size:
            return f"{days // size} {word}{'s' if days // size > 1 else ''} ago"
    return "today"


@profile_routes.get("/photo/<int:person>")
def photo(person):
    if person != g.user["id"] and not g.user["is_owner"]:
        abort(404)                               # only the person and the admin
    with connect() as db:
        row = db.execute("SELECT data FROM photos WHERE user_id = ?", (person,)).fetchone() or abort(404)
    return Response(row["data"], mimetype="image/jpeg")


@profile_routes.post("/api/profile/photo")
def save_photo():
    """{"photo": the JPEG as base64 text}, or an empty text to remove the picture."""
    text = json_body().get("photo")
    try:
        data = base64.b64decode(text, validate=True) if isinstance(text, str) else b"?"
    except (binascii.Error, ValueError):
        data = b"?"
    if data and not (data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9") and len(data) <= MOST_BYTES):
        abort(400, "This picture does not work. Choose a JPG or PNG picture.")
    changed = int(time.time() * 1000) if data else None        # part of the address, so that a new picture shows at once
    with connect() as db:
        if data:
            db.execute("INSERT OR REPLACE INTO photos VALUES (me(), ?)", (data,))
        else:
            db.execute("DELETE FROM photos WHERE user_id = me()")
        db.execute("UPDATE users SET photo = ? WHERE id = me()", (changed,))
    return jsonify(ok=True, photo=f"/photo/{g.user['id']}?v={changed}" if data else None)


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
        now = db.execute("SELECT password FROM users WHERE id = me()").fetchone()["password"]
        if has_password(now) and not check_password_hash(now, old):
            abort(400, "Your old password is wrong.")
        fresh = generate_password_hash(new)
        db.execute("UPDATE users SET password = ? WHERE id = me()", (fresh,))
    session["mark"] = session_mark(fresh)        # this browser stays logged in, all others must log in again
    return jsonify(ok=True)
