"""Sign up, log in and log out."""
import hashlib
import re
import secrets
import time
from datetime import timedelta
from urllib.parse import quote

from flask import Blueprint, abort, g, jsonify, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import connect
from routes.helpers import json_body

account_routes = Blueprint("accounts", __name__)

OPEN_TO_ALL = {"static", "accounts.login_page", "accounts.signup_page", "accounts.login", "accounts.signup", "pages.home"}
MIN_PASSWORD = 8
MAX_TRIES, WAIT = 5, 15 * 60                 # after 5 wrong passwords, wait 15 minutes
ONLINE = 5 * 60                              # a person counts as online for 5 minutes after the last click
wrong_tries = {}                             # (address, account) -> times of the wrong passwords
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
            g.user = db.execute("SELECT * FROM users WHERE id = ?", (session["user"],)).fetchone()
            if g.user and not secrets.compare_digest(str(session.get("mark")), session_mark(g.user["password"])):
                g.user = None                # the password was changed after this login
            if g.user and (g.user["seen_until"] or 0) < time.time() + ONLINE - 60:         # saved once a minute, not with every click
                db.execute("UPDATE users SET seen_until = ? WHERE id = ?", (time.time() + ONLINE, g.user["id"]))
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


def short_text(body, name):
    value = body.get(name)
    return value if isinstance(value, str) and len(value) <= 200 else ""


def plain_phone(text):
    """+91 98765 43210 and 098765 43210 become 9876543210. Empty if it is not a phone number."""
    digits = re.sub(r"\D", "", text) if re.fullmatch(r"[+\d\s()-]+", text) else ""
    return re.sub(r"^(91|0)(?=\d{10}$)", "", digits)


def session_mark(password_hash):
    """A sign of the current password inside the cookie. With a new password, all old logins stop working."""
    return hashlib.sha256(password_hash.encode()).hexdigest()[:24]


def _start_session(db, user_id):
    db.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP, logins = logins + 1 WHERE id = ?", (user_id,))
    session.clear()
    session["user"], session.permanent = user_id, True
    session["mark"] = session_mark(db.execute("SELECT password FROM users WHERE id = ?", (user_id,)).fetchone()["password"])


@account_routes.post("/api/signup")
def signup():
    body = json_body()
    name, email, password = " ".join(short_text(body, "name").split()), short_text(body, "email").strip().lower(), short_text(body, "password")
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
    who, password = short_text(body, "email").strip().lower(), short_text(body, "password")      # an email, a username or a phone number
    with connect() as db:
        user = db.execute("SELECT id, password, is_owner FROM users WHERE email = ? OR username = ? OR phone = ? OR (? = 'admin' AND is_owner = 1)",
                          (who, who, plain_phone(who) or None, who)).fetchone()
    now, key = time.time(), (request.remote_addr, user["id"] if user else who)       # one count for all names of an account
    for old in [k for k, times in wrong_tries.items() if now - times[-1] > WAIT]:
        wrong_tries.pop(old, None)
    if len(wrong_tries.get(key, ())) >= MAX_TRIES:
        abort(429, "Too many wrong passwords. Wait 15 minutes and try again.")
    with connect() as db:
        if not check_password_hash(user["password"] if user else NOBODY, password) or not user:
            wrong_tries.setdefault(key, []).append(now)
            abort(400, "The login name or the password is wrong.")
        wrong_tries.pop(key, None)
        _start_session(db, user["id"])
    return jsonify(ok=True, admin=bool(user["is_owner"]))


@account_routes.post("/api/logout")
def logout():
    json_body()                              # only JSON is accepted, so another website cannot log you out
    if g.user:
        with connect() as db:
            db.execute("UPDATE users SET seen_until = ? WHERE id = me()", (time.time(),))
    session.clear()
    return jsonify(ok=True)
