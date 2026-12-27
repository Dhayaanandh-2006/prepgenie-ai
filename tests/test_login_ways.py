"""Logging in with a code by email or with Google, and the photo. Mails and Google are only pretended."""
import base64

import pytest

import config
from database import connect
from routes import accounts, google
from test_accounts import ANN, another
from test_signup_code import mails                       # noqa: F401  (a fixture)

JPEG = b"\xff\xd8\xff\xe0" + b"x" * 50 + b"\xff\xd9"


def checked(email="ann@example.com"):
    with connect() as db:
        db.execute("UPDATE users SET verified = 1 WHERE email = ?", (email,))


@pytest.fixture
def ann(client):
    ann = another(client)
    checked()
    return ann


def test_login_with_a_code(client, ann, mails, monkeypatch):
    monkeypatch.setattr(accounts, "CODE_WAIT", 0)
    new = client.application.test_client()
    assert "Continue with email code" in new.get("/login").text
    assert new.post("/api/login/code", json={"email": " Ann@Example.com "}).json["verify"] == "ann@example.com"
    code = mails[-1][1]
    assert new.post("/api/signup/verify", json={"code": code}).status_code == 400                       # a login code makes no account
    assert client.application.test_client().post("/api/login/code/verify", json={"code": code}).status_code == 400       # another browser
    assert new.post("/api/login/code/verify", json={"code": f"{(int(code) + 1) % 10**6:06d}"}).status_code == 400
    assert new.get("/plan").status_code == 302
    assert new.post("/api/login/code/verify", json={"code": code}).status_code == 200
    assert "ann@example.com" in new.get("/profile").text and new.get("/admin").status_code == 404
    assert client.application.test_client().post("/api/login/code/verify", json={"code": code}).status_code == 400


def test_a_sign_up_code_is_no_login_code(client, mails):
    new = client.application.test_client()
    new.post("/api/signup", json=ANN)
    assert new.post("/api/login/code/verify", json={"code": mails[-1][1]}).status_code == 400


def test_who_needs_the_password(client, mails):
    another_one = client.application.test_client()
    with connect() as db:
        db.execute("INSERT INTO users (name, email, password, is_owner) VALUES ('Bob', 'bob@example.com', 'x', 0)")
    checked("test@example.com")
    for email, status in (("test@example.com", 403), ("bob@example.com", 403), ("nobody@example.com", 400)):       # the admin, not checked, unknown
        assert another_one.post("/api/login/code", json={"email": email}).status_code == status, email
    assert not mails


def test_no_code_button_without_mail(client):
    page = client.application.test_client().get("/login").text
    assert "by email" not in page and "Google" not in page
    assert client.application.test_client().post("/api/login/code", json={"email": "test@example.com"}).status_code == 503


@pytest.fixture
def person(monkeypatch):
    """What the pretended Google tells us."""
    person = {"email": "Gina@example.com", "email_verified": True, "name": "Gina <b>G</b>"}
    monkeypatch.setattr(config, "GOOGLE_ID", "x")
    monkeypatch.setattr(config, "GOOGLE_SECRET", "y")
    monkeypatch.setattr(google, "_ask_google", lambda code: person)
    return person


def come_back(browser):
    where = browser.get("/login/google").location
    assert where.startswith("https://accounts.google.com/")
    return browser.get("/login/google/back?code=1&state=" + where.split("state=")[1].split("&")[0])


def test_google(client, person):
    gina = client.application.test_client()
    assert "Continue with Google" in gina.get("/login").text
    assert come_back(gina).location == "/profile?new=1"
    page = gina.get("/profile").text
    assert "Set a password" in page and "Gina <b>" not in page and gina.get("/admin").status_code == 404
    assert client.application.test_client().post("/api/login", json={"email": "gina@example.com", "password": "!"}).status_code == 400
    assert gina.post("/api/profile/password", json={"new": "long enough"}).status_code == 200                 # the first password
    assert gina.post("/api/profile/password", json={"new": "other secret"}).status_code == 400               # now the old one is needed
    again = client.application.test_client()
    assert come_back(again).location == "/" and "gina@example.com" in again.get("/profile").text


def test_google_refuses(client, person):
    new = client.application.test_client()
    assert new.get("/login/google/back?code=1&state=").status_code == 400
    new.get("/login/google")
    assert new.get("/login/google/back?code=1&state=wrong").status_code == 400
    for change in ({"email_verified": False}, {"email": "test@example.com"}, {"email": ""}):                  # not checked, the admin, nothing
        person.update({"email": "gina@example.com", "email_verified": True} | change)
        assert come_back(new).status_code == 403 and new.get("/plan").status_code == 302, change


def test_photo(client, ann):
    text = base64.b64encode(JPEG).decode()
    where = ann.post("/api/profile/photo", json={"photo": text}).json["photo"]
    reply = ann.get(where)
    assert reply.data == JPEG and reply.mimetype == "image/jpeg" and where in ann.get("/plan").text
    assert client.get(where).status_code == 200 and where in client.get("/admin/students").text               # the admin
    bob = another(client, ANN | {"email": "bob@example.com"})
    assert bob.get(where).status_code == 404 and client.application.test_client().get(where).status_code == 302
    for bad in ("%%%", base64.b64encode(b"<svg onload=1>").decode(), 5, None, base64.b64encode(b"\xff\xd8\xff" + b"x" * 100_000 + b"\xff\xd9").decode()):
        assert ann.post("/api/profile/photo", json={"photo": bad}).status_code == 400
    assert ann.post("/api/profile/photo", json={"photo": ""}).json["photo"] is None and ann.get(where).status_code == 404
