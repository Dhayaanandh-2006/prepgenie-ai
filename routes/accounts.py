"""Sign up, log in and log out."""
import hashlib
import hmac
import logging
import re
import secrets
import time
from datetime import timedelta
from urllib.parse import quote

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

import config
import mailer
from database import connect
from routes.helpers import json_body

account_routes = Blueprint("accounts", __name__)

OPEN_TO_ALL = {"static", "accounts.login_page", "accounts.signup_page", "accounts.login", "accounts.signup", "accounts.verify_signup", "accounts.new_code", "accounts.login_code", "accounts.login_with_code", "google.start", "google.back", "pages.home"}
MIN_PASSWORD = 8
MAX_TRIES, WAIT = 5, 15 * 60                 # after 5 wrong passwords, wait 15 minutes
CODE_LASTS, CODE_WAIT, CODE_TRIES = 10 * 60, 60, 5         # seconds, seconds between two mails, wrong tries for one code
MOST_MAILS = 5                               # for one email address in an hour
MOST_MAILS_FROM = 60                         # for one internet address in an hour. A college shares one address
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
    return redirect("/") if g.user else render_template("account.html", new=False, codes=mailer.ready(), google=_google())


@account_routes.get("/signup")
def signup_page():
    return redirect("/") if g.user else render_template("account.html", new=True, codes=mailer.ready(), google=_google())


def _google():
    return bool(config.GOOGLE_ID and config.GOOGLE_SECRET)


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
    if not re.fullmatch(r"[^@\s,;:<>()\"\[\]\\]+@[^@\s,;:<>()\"\[\]\\]+\.[a-z0-9-]{2,}", email):
        abort(400, "Type a correct email address.")
    if len(password) < MIN_PASSWORD:
        abort(400, f"The password needs at least {MIN_PASSWORD} letters or numbers.")
    if mailer.ready():
        with connect() as db:
            if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
                abort(409, "This email already has an account. Log in instead.")
        return _send_code("signup", name, email, generate_password_hash(password))
    with connect() as db:
        _new_account(db, name, email, generate_password_hash(password))
    return jsonify(ok=True)


def _new_account(db, name, email, password_hash, verified=0):
    # The first account is the owner. Checking and saving in one step, so there can be only one.
    new = db.execute("INSERT OR IGNORE INTO users (name, email, password, verified, is_owner) SELECT ?, ?, ?, ?, NOT EXISTS (SELECT 1 FROM users)", (name, email, password_hash, verified))
    if not new.rowcount:
        abort(409, "This email already has an account. Log in instead.")
    if db.execute("SELECT is_owner FROM users WHERE id = ?", (new.lastrowid,)).fetchone()["is_owner"]:
        _keep_old_work(db, new.lastrowid)
    _start_session(db, new.lastrowid)


# ---- The code by email ----
def _hidden(number, code):
    """Six digits are quickly guessed from a plain hash, so our secret key is mixed in."""
    return hmac.new(current_app.secret_key.encode(), f"{number}:{code}".encode(), "sha256").hexdigest()


def _send_code(purpose, name, email, password_hash):
    """purpose is "signup" or "login". The number stays in the cookie under that name, so a code for one never works for the other."""
    now, number, code = time.time(), secrets.token_urlsafe(24), f"{secrets.randbelow(10**6):06d}"
    with connect() as db:
        db.execute("DELETE FROM signups WHERE sent_at < ?", (now - 3600,))
        sent = db.execute("SELECT COUNT(*) AS n, MAX(sent_at) AS last FROM signups WHERE email = ?", (email,)).fetchone()
        if sent["last"] and now - sent["last"] < CODE_WAIT:
            abort(429, f"A code was just sent. Wait {int(CODE_WAIT - now + sent['last']) + 1} seconds, then ask for a new one.")
        if sent["n"] >= MOST_MAILS or db.execute("SELECT COUNT(*) FROM signups WHERE address = ?", (request.remote_addr,)).fetchone()[0] >= MOST_MAILS_FROM:
            abort(429, "Too many codes were sent. Try again in an hour.")
        db.execute("INSERT INTO signups (id, name, email, password, code, address, sent_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (number, name, email, password_hash, _hidden(number, code), request.remote_addr or "", now))
    try:
        mailer.send(email, f"{code} is your PrepGenie AI code",
                    f"Your code is {code}\n\nType it on the page where you asked for it. It works for {CODE_LASTS // 60} minutes. Never tell it to anybody.\n\nDid you not ask for a code? Then ignore this mail. Nothing happens without the code.")
    except (OSError, ValueError) as error:
        logging.getLogger(__name__).warning("The code could not be sent: %s", type(error).__name__)
        with connect() as db:
            db.execute("DELETE FROM signups WHERE id = ?", (number,))
        abort(502, "The mail could not be sent. Check your email address and try again.")
    session[purpose] = number                    # only the browser that started can finish, so nobody can slip in another password
    return jsonify(ok=True, verify=email, wait=CODE_WAIT)


def _started(db, purpose):
    return db.execute("SELECT * FROM signups WHERE id = ?", (session.get(purpose),)).fetchone() or abort(400, "Start again: ask for a new code.")


def _right_code(purpose):
    """Gives back what was saved when the code was sent. Stops with an error if the code is wrong or old."""
    code = re.sub(r"\s", "", short_text(json_body(), "code"))
    with connect() as db:                        # counts the try first and saves it, so that many tries at once do not help
        row = _started(db, purpose)
        db.execute("UPDATE signups SET tries = tries + 1 WHERE id = ?", (row["id"],))
        tries = db.execute("SELECT tries FROM signups WHERE id = ?", (row["id"],)).fetchone()["tries"]
    if tries > CODE_TRIES or time.time() - row["sent_at"] > CODE_LASTS:
        abort(400, "This code does not work any more. Ask for a new one.")
    if not hmac.compare_digest(_hidden(row["id"], code), row["code"]):
        abort(400, "The code is wrong. Look at the newest mail." + (f" {CODE_TRIES - tries} tries left." if tries < CODE_TRIES else " Ask for a new code."))
    return row


@account_routes.post("/api/signup/code")
def new_code():
    json_body()
    with connect() as db:
        old = _started(db, "signup")
    return _send_code("signup", old["name"], old["email"], old["password"])


@account_routes.post("/api/signup/verify")
def verify_signup():
    row = _right_code("signup")
    with connect() as db:
        _new_account(db, row["name"], row["email"], row["password"], verified=1)
        db.execute("DELETE FROM signups WHERE email = ?", (row["email"],))
    return jsonify(ok=True)


# ---- Log in without the password: a code by email, or Google (routes/google.py) ----
def without_password(db, email):
    """The account for this email, or None. The admin always needs the password. So does an account whose email was never
    checked, because somebody else could have made it with this address."""
    user = db.execute("SELECT id, is_owner, verified FROM users WHERE email = ?", (email,)).fetchone()
    if user and (user["is_owner"] or not user["verified"]):
        abort(403, "This account needs its password. Log in with the password.")
    return user


@account_routes.post("/api/login/code")
def login_code():
    email = short_text(json_body(), "email").strip().lower()
    if not mailer.ready():
        abort(503, "Codes by email are not switched on yet. Log in with your password.")
    with connect() as db:
        if not without_password(db, email):
            abort(400, "There is no account with this email. Sign up first.")
    return _send_code("login", "", email, "")


@account_routes.post("/api/login/code/verify")
def login_with_code():
    row = _right_code("login")
    with connect() as db:
        user = without_password(db, row["email"]) or abort(400, "There is no account with this email. Sign up first.")
        db.execute("DELETE FROM signups WHERE email = ?", (row["email"],))
        _start_session(db, user["id"])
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
