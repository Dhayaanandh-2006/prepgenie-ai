"""Signing up with a code by email. The mails are only pretended."""
import re

import pytest

import config
import mailer
from database import connect
from routes import accounts
from test_accounts import ANN


@pytest.fixture
def mails(client, monkeypatch):
    sent = []
    monkeypatch.setattr(config, "MAIL_USER", "genie@example.com")
    monkeypatch.setattr(config, "MAIL_PASSWORD", "x")
    monkeypatch.setattr(mailer, "send", lambda to, subject, text: sent.append((to, re.search(r"\d{6}", text)[0])))
    return sent


def later(monkeypatch, seconds):
    real = accounts.time.time
    monkeypatch.setattr(accounts.time, "time", lambda: real() + seconds)


def test_account_only_with_the_right_code(client, mails):
    ann = client.application.test_client()
    assert "Send me the code" in ann.get("/signup").text
    assert ann.post("/api/signup", json=ANN).json["verify"] == "ann@example.com"
    code = mails[0][1]
    wrong = f"{(int(code) + 1) % 10**6:06d}"
    assert ann.get("/plan").status_code == 302 and ann.post("/api/login", json=ANN).status_code == 400          # no account yet
    assert ann.post("/api/signup/verify", json={"code": wrong}).status_code == 400
    stranger = client.application.test_client()
    assert stranger.post("/api/signup/verify", json={"code": code}).status_code == 400                             # another browser
    with connect() as db:
        assert code not in str([tuple(r) for r in db.execute("SELECT * FROM signups")])
    assert ann.post("/api/signup/verify", json={"code": f"{code[:3]} {code[3:]}"}).status_code == 200
    assert ann.get("/plan").status_code == 200 and ann.get("/admin").status_code == 404
    assert client.application.test_client().post("/api/signup", json=ANN).status_code == 409


def test_code_stops_after_five_wrong_tries(client, mails):
    ann = client.application.test_client()
    ann.post("/api/signup", json=ANN)
    code = mails[0][1]
    for n in range(5):
        assert ann.post("/api/signup/verify", json={"code": f"{(int(code) + n + 1) % 10**6:06d}"}).status_code == 400
    assert ann.post("/api/signup/verify", json={"code": code}).status_code == 400


def test_old_code_and_new_code(client, mails, monkeypatch):
    ann = client.application.test_client()
    ann.post("/api/signup", json=ANN)
    assert ann.post("/api/signup/code", json={}).status_code == 429 and len(mails) == 1                         # too soon
    later(monkeypatch, 11 * 60)
    assert ann.post("/api/signup/verify", json={"code": mails[0][1]}).status_code == 400
    assert ann.post("/api/signup/code", json={}).status_code == 200
    assert ann.post("/api/signup/verify", json={"code": mails[1][1]}).status_code == 200


def test_not_too_many_mails(client, mails, monkeypatch):
    monkeypatch.setattr(accounts, "CODE_WAIT", 0)
    ann = client.application.test_client()
    assert [ann.post("/api/signup", json=ANN).status_code for _ in range(6)] == [200] * 5 + [429] and len(mails) == 5
    for bad in ("a@x.com,b@x.com", "Ann <a@x.com>", "a@x.com\nBcc: b@x.com", "a@x"):
        assert ann.post("/api/signup", json=ANN | {"email": bad}).status_code == 400, bad


def test_mail_does_not_work(client, mails, monkeypatch):
    def broken(*_):
        raise OSError("secret")
    monkeypatch.setattr(mailer, "send", broken)
    ann = client.application.test_client()
    reply = ann.post("/api/signup", json=ANN)
    assert reply.status_code == 502 and "secret" not in reply.text
    monkeypatch.setattr(mailer, "send", lambda *_: None)
    assert ann.post("/api/signup", json=ANN).status_code == 200                                                   # may try again at once
