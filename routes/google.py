""""Continue with Google". Google checks the person and tells us the name and the email address. The Google password never reaches this website."""
import logging
import secrets
from urllib.parse import urlencode

import requests
from flask import Blueprint, abort, redirect, request, session, url_for

import config
from database import connect
from routes.accounts import _new_account, _start_session, without_password

google_routes = Blueprint("google", __name__)
ASK, TOKEN, PERSON = "https://accounts.google.com/o/oauth2/v2/auth", "https://oauth2.googleapis.com/token", "https://openidconnect.googleapis.com/v1/userinfo"


@google_routes.get("/login/google")
def start():
    if not (config.GOOGLE_ID and config.GOOGLE_SECRET):
        abort(404)
    session["google"] = secrets.token_urlsafe(24)        # comes back from Google, so nobody can send a person to somebody else's login
    return redirect(ASK + "?" + urlencode({"client_id": config.GOOGLE_ID, "redirect_uri": url_for("google.back", _external=True), "response_type": "code",
                                           "scope": "openid email profile", "state": session["google"], "prompt": "select_account"}))


@google_routes.get("/login/google/back")
def back():
    state, code = session.pop("google", None), request.args.get("code")
    if not state or not secrets.compare_digest(state.encode(), request.args.get("state", "").encode()):
        abort(400, "This login is too old. Go back to the login page and try again.")
    if not code:
        return redirect("/login")                        # the person pressed Cancel at Google
    person = _ask_google(code)
    email = str(person.get("email", "")).strip().lower()
    if not email or person.get("email_verified") is not True:
        abort(403, "Google has not checked this email address. Use another way to log in.")
    with connect() as db:
        user = without_password(db, email)
        if user:
            _start_session(db, user["id"])
            return redirect("/")
        if not db.execute("SELECT 1 FROM users").fetchone():
            abort(403, "The first account belongs to the admin and needs a password. Sign up with your email first.")
        name = " ".join(str(person.get("name") or email.split("@")[0]).split())[:80]
        _new_account(db, name, email, "!" + secrets.token_hex(32), verified=1)       # not a hash, so no password fits
    return redirect("/profile?new=1")


def _ask_google(code):
    try:
        reply = requests.post(TOKEN, data={"code": code, "client_id": config.GOOGLE_ID, "client_secret": config.GOOGLE_SECRET,
                                           "redirect_uri": url_for("google.back", _external=True), "grant_type": "authorization_code"}, timeout=(5, 12))
        reply.raise_for_status()
        person = requests.get(PERSON, headers={"Authorization": "Bearer " + reply.json()["access_token"]}, timeout=(5, 12))
        person.raise_for_status()
        return person.json()
    except (requests.RequestException, KeyError, ValueError) as error:
        logging.getLogger(__name__).warning("Google login failed: %s", type(error).__name__)
        abort(502, "Google did not answer. Try again, or use another way to log in.")
