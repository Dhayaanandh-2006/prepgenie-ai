"""Sign up, log in, log out, and the list of members for the owner."""
import csv
import io
import re
import secrets
import time
from datetime import timedelta
from urllib.parse import quote

from flask import Blueprint, Response, abort, g, jsonify, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import connect
from routes.helpers import json_body

account_routes = Blueprint("accounts", __name__)

OPEN_TO_ALL = {"static", "accounts.login_page", "accounts.signup_page", "accounts.login", "accounts.signup"}
MIN_PASSWORD = 8
MAX_TRIES, WAIT = 5, 15 * 60                 # after 5 wrong passwords, wait 15 minutes
wrong_tries = {}                             # (address, email) -> times of the wrong passwords
NOBODY = generate_password_hash(secrets.token_hex())       # checked for unknown emails, so both cases take equally long


def prepare(app):
    """Cookies are signed with a secret key. It is made once and stays in the database, never in the code."""
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO settings VALUES ('secret_key', ?)", (secrets.token_hex(32),))
        app.secret_key = db.execute("SELECT value FROM settings WHERE name = 'secret_key'").fetchone()["value"]
    # Lax: another website cannot send requests with this cookie
    app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_HTTPONLY=True, PERMANENT_SESSION_LIFETIME=timedelta(days=30))


@account_routes.before_app_request
def only_members():
    g.user = None
    if request.endpoint == "static":
        return None
    if "user" in session:
        with connect() as db:
            g.user = db.execute("SELECT id, name, email, is_owner FROM users WHERE id = ?", (session["user"],)).fetchone()
    if g.user or request.endpoint in OPEN_TO_ALL:
        return None
    if request.path.startswith("/api/"):
        abort(401, "Log in first.")
    return redirect("/login?next=" + quote(request.full_path.rstrip("?")))


@account_routes.app_context_processor
def user_for_templates():
    return {"user": g.get("user")}


@account_routes.get("/login")
def login_page():
    return redirect("/") if g.user else render_template("account.html", new=False)


@account_routes.get("/signup")
def signup_page():
    return redirect("/") if g.user else render_template("account.html", new=True)


def _text(body, name):
    value = body.get(name)
    return value if isinstance(value, str) and len(value) <= 200 else ""


def _start_session(db, user_id):
    db.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP, logins = logins + 1 WHERE id = ?", (user_id,))
    session.clear()
    session["user"], session.permanent = user_id, True


@account_routes.post("/api/signup")
def signup():
    body = json_body()
    name, email, password = " ".join(_text(body, "name").split()), _text(body, "email").strip().lower(), _text(body, "password")
    if not 2 <= len(name) <= 80:
        abort(400, "Type your name.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        abort(400, "Type a correct email address.")
    if len(password) < MIN_PASSWORD:
        abort(400, f"The password needs at least {MIN_PASSWORD} letters or numbers.")
    with connect() as db:
        # The first account is the owner. Checking and saving in one step, so there can be only one.
        new = db.execute("INSERT OR IGNORE INTO users (name, email, password, is_owner) SELECT ?, ?, ?, NOT EXISTS (SELECT 1 FROM users)",
                         (name, email, generate_password_hash(password)))
        if not new.rowcount:
            abort(409, "This email already has an account. Log in instead.")
        if db.execute("SELECT is_owner FROM users WHERE id = ?", (new.lastrowid,)).fetchone()["is_owner"]:
            _keep_old_work(db, new.lastrowid)
        _start_session(db, new.lastrowid)
    return jsonify(ok=True)


def _keep_old_work(db, owner):
    """Answers and bookmarks from before there was a login belong to the owner."""
    db.execute("UPDATE attempts SET user_id = ? WHERE user_id IS NULL", (owner,))
    db.execute("UPDATE mocks SET user_id = ? WHERE user_id IS NULL", (owner,))
    db.execute("INSERT OR IGNORE INTO bookmarks SELECT ?, id FROM questions WHERE bookmarked = 1", (owner,))


@account_routes.post("/api/login")
def login():
    body = json_body()
    email, password = _text(body, "email").strip().lower(), _text(body, "password")
    now, key = time.time(), (request.remote_addr, email)
    for old in [k for k, times in wrong_tries.items() if now - times[-1] > WAIT]:
        wrong_tries.pop(old, None)
    if len(wrong_tries.get(key, ())) >= MAX_TRIES:
        abort(429, "Too many wrong passwords. Wait 15 minutes and try again.")
    with connect() as db:
        user = db.execute("SELECT id, password FROM users WHERE email = ?", (email,)).fetchone()
        if not check_password_hash(user["password"] if user else NOBODY, password) or not user:
            wrong_tries.setdefault(key, []).append(now)
            abort(400, "The email or the password is wrong.")
        wrong_tries.pop(key, None)
        _start_session(db, user["id"])
    return jsonify(ok=True)


@account_routes.post("/api/logout")
def logout():
    json_body()                              # only JSON is accepted, so another website cannot log you out
    session.clear()
    return jsonify(ok=True)


COLUMNS = ("Name", "Email", "Signed up", "Last login", "Logins", "Questions answered")


def _members():
    if not g.user["is_owner"]:
        abort(403, "Only the owner of this website can see the members.")
    with connect() as db:
        return [tuple(row) for row in db.execute("""
            SELECT name, email, strftime('%Y-%m-%d %H:%M', created_at, 'localtime'), strftime('%Y-%m-%d %H:%M', last_login, 'localtime'),
                   logins, (SELECT COUNT(*) FROM attempts WHERE user_id = users.id) FROM users ORDER BY id""")]


@account_routes.get("/members")
def members():
    return render_template("members.html", columns=COLUMNS, rows=_members())


@account_routes.get("/members.csv")
def members_file():
    file = io.StringIO()
    # A name like "=1+1" must stay text and not become a formula in Excel
    safe = lambda value: "'" + value if isinstance(value, str) and value[:1] in "=+-@\t\r" else value
    csv.writer(file).writerows([COLUMNS, *([safe(value) for value in row] for row in _members())])
    return Response("\ufeff" + file.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=members.csv"})
