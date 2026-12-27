"""The profile and the admin area."""
import time

import pytest

from database import connect
from test_accounts import ANN, another

GOOD = {"name": "Ann B", "phone": "+91 98765 43210", "college": "City College", "branch": "ece", "batch": 2027, "goal": "Engineer", "colour": "pink"}


@pytest.mark.parametrize("page", ["", "/students", "/subscriptions", "/payments", "/experiences"])
def test_only_the_admin_sees_the_admin_area(client, page):
    ann = another(client)
    assert client.get("/admin" + page).status_code == 200 and ann.get("/admin" + page).status_code == 404
    assert client.application.test_client().get("/admin" + page).status_code == 302
    for place in ("/", "/plan", "/profile", "/companies", "/tools"):
        assert 'href="/admin"' in client.get(place).text and "/admin" not in ann.get(place).text and "Admin area" not in ann.get(place).text, place


def test_only_the_admin_sees_the_usage(client):
    ann = another(client)
    for page in ("/usage", "/api/usage"):
        assert client.get(page).status_code == 200 and ann.get(page).status_code == 404, page


def test_profile(client):
    ann = another(client)
    assert ann.get("/profile?new=1").status_code == 200 and ann.post("/api/profile", json=GOOD | {"is_owner": 1, "id": 1}).status_code == 200
    page = ann.get("/profile").text
    assert "City College" in page and "9876543210" in page and ann.get("/admin").status_code == 404
    assert "Ann B" not in client.get("/profile").text
    for wrong in ({"name": ""}, {"phone": "123"}, {"phone": "hello"}, {"branch": "x"}, {"batch": 5}, {"batch": "2027"}):
        assert ann.post("/api/profile", json=GOOD | wrong).status_code == 400, wrong
    assert client.post("/api/profile", json=GOOD).status_code == 409                      # a phone number belongs to one account
    assert client.application.test_client().post("/api/login", json={"email": "9876543210", "password": ANN["password"]}).json == {"ok": True, "admin": False}


def test_new_password_ends_other_logins(client):
    ann, phone = another(client), client.application.test_client()
    phone.post("/api/login", json=ANN)
    assert ann.post("/api/profile/password", json={"old": "wrong", "new": "new-secret"}).status_code == 400
    assert ann.post("/api/profile/password", json={"old": ANN["password"], "new": "short"}).status_code == 400
    assert phone.get("/").status_code == 200
    assert ann.post("/api/profile/password", json={"old": ANN["password"], "new": "new-secret"}).status_code == 200
    assert ann.get("/").status_code == 200 and phone.get("/plan").status_code == 302


def test_admin_sees_logins_and_subscriptions(client):
    ann = another(client, ANN | {"name": "<b>Ann</b>"})
    ann.get("/")
    seen = client.get("/admin/students").text
    assert "ann@example.com" in seen and "Online" in seen and "<b>Ann" not in seen
    ann.post("/api/logout", json={})
    assert ">Online<" not in client.get("/admin/students").text
    assert "Active (0)" in client.get("/admin/subscriptions").text
    with connect() as db:
        db.execute("UPDATE users SET companies_until = ? WHERE email = 'ann@example.com'", (time.time() + 86400 * 30 - 5,))
        db.execute("INSERT INTO payments (user_id, link_id, url, amount, days, status, created_at, paid_at) SELECT id, 'x', 'x', 4900, 30, 'paid', 1, 2 FROM users WHERE is_owner = 0")
    page = client.get("/admin/subscriptions").text
    assert "Active (1)" in page and "30 days left" in page and "₹49" in client.get("/admin/payments").text and "₹49" in client.get("/admin").text
    with connect() as db:
        db.execute("UPDATE users SET companies_until = 5 WHERE is_owner = 0")
    assert "Ended (1)" in client.get("/admin/subscriptions").text
