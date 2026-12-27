"""The paid Companies section: the lock, and paying with a pretend Razorpay."""
import time

import pytest

import config
from ai import chat
from database import connect
from pipeline.companies import COMPANIES
from routes import payments
from test_accounts import ANN, another


class Razorpay:
    """Pretends to be Razorpay. Change .status to pay."""
    def __init__(self):
        self.status, self.paid, self.made, self.asked, self.broken = "created", 0, [], 0, False

    def request(self, method, url, auth, timeout, json=None):
        assert url.startswith("https://api.razorpay.com/v1/payment_links") and auth == ("rzp_test_x", "secret")
        if self.broken:
            raise payments.requests.ConnectionError("secret")
        if method == "POST":
            self.made.append(json)
            body = {"id": f"plink_{len(self.made)}", "short_url": f"https://rzp.io/{len(self.made)}"}
        else:
            self.asked += 1
            body = {"status": self.status, "amount_paid": self.paid, "currency": "INR"}
        return type("Reply", (), {"raise_for_status": lambda _: None, "json": lambda _: body})()


@pytest.fixture
def bank(monkeypatch):
    pretend = Razorpay()
    monkeypatch.setattr(config, "RAZORPAY_KEY_ID", "rzp_test_x")
    monkeypatch.setattr(config, "RAZORPAY_KEY_SECRET", "secret")
    monkeypatch.setattr(payments.requests, "request", pretend.request)
    return pretend


def is_open(person):
    return "data-ids=" in person.get("/companies/tcs").text


def test_everything_of_the_companies_is_locked(client, monkeypatch):
    topic = client.post("/api/companies/soliton", json={}).json["topic_id"]                # the admin pays nothing
    question = client.get(f"/api/topics/{topic}").json["questions"][0]["id"]
    ann = another(client)
    for key in COMPANIES:
        page = ann.get("/companies/" + key).text
        assert "₹99 <span>for 30 days" in page and "data-ids=" not in page and "not switched on yet" in page
        assert ann.post("/api/companies/" + key, json={}).status_code == 403
    assert ann.get("/companies").status_code == 200 and ann.get("/companies/nobody").status_code == 404
    for path in (f"/topic/{topic}", f"/export/{topic}", f"/api/topics/{topic}", f"/api/topics/{topic}?answers=1"):
        assert client.get(path).status_code == 200 and ann.get(path).status_code == 404, path
    for action, body in (("answer", {}), ("attempt", {"correct": True}), ("bookmark", {"saved": True}), ("report", {"reason": "x"})):
        assert ann.post(f"/api/questions/{question}/{action}", json=body).status_code == 404, action
    assert ann.post("/api/chat", json={"messages": [{"role": "user", "content": "Explain"}], "question": question}).status_code == 404
    assert ann.get("/api/topics").json == [] and len(client.get("/api/topics").json) == 1
    for wanted in ({}, {"topic_id": topic}):
        assert ann.post("/api/mocks", json={"count": 5, "minutes": 5} | wanted).status_code == 400
    name = COMPANIES["soliton"]["topic"]
    assert ann.post("/api/generate", json={"topic": name, "difficulty": "mixed", "sections": ["mcq"], "count": 1}).status_code == 400
    # Genie knows the company questions only for people who paid
    seen = []
    monkeypatch.setattr(config, "SMART_AI_KEY", "x")
    monkeypatch.setattr(chat, "_smart", lambda model, context, messages: seen.append(context) or ["ok"])
    for person in (ann, client):
        person.post("/api/chat", json={"messages": [{"role": "user", "content": "Ask me a Soliton question"}]})
    assert "SOLVED EXAMPLES" not in seen[0] and "SOLVED EXAMPLES" in seen[1]


def test_paying_opens_the_companies_for_30_days(client, bank):
    ann, ben = another(client), another(client, ANN | {"email": "ben@example.com"})
    assert "Pay ₹99" in ann.get("/companies").text
    assert ann.post("/api/pay", json={}).json["url"] == ann.post("/api/pay", json={}).json["url"] == "https://rzp.io/1"      # a second click makes no second page
    assert len(bank.made) == 1 and bank.made[0]["amount"] == 9900 and bank.made[0]["callback_url"] == "http://localhost/pay/done"
    assert "ann" not in str(bank.made).lower()                       # no name and no email is sent
    # coming back without paying, also with a made-up address, opens nothing
    assert ann.get("/pay/done?razorpay_payment_link_status=paid&razorpay_payment_id=pay_1").location == "/companies" and not is_open(ann)
    bank.status, bank.paid = "paid", 100
    assert not is_open(ann)                                          # paid, but too little
    bank.paid = 9900
    assert not is_open(ben)                                          # somebody else's payment
    ann.get("/pay/done")
    assert is_open(ann) and not is_open(ben) and "Open for 30 more days" in ann.get("/companies").text
    assert ann.post("/api/companies/tcs", json={}).status_code == 200 and len(ann.get("/api/topics").json) == 1
    asked = bank.asked
    ann.get("/pay/done"), ann.get("/pay/done")                       # one payment counts once
    assert bank.asked == asked and "Open for 30 more days" in ann.get("/companies").text
    with connect() as db:
        db.execute("UPDATE users SET companies_until = ? WHERE email = 'ann@example.com'", (time.time() + 2 * 86400 - 60,))
    assert "Add 30 days for ₹99" in ann.get("/companies").text
    ann.post("/api/pay", json={}), ann.get("/pay/done")              # paying early keeps the days that are left
    assert "Open for 32 more days" in ann.get("/companies").text
    with connect() as db:
        db.execute("UPDATE users SET companies_until = ? WHERE email = 'ann@example.com'", (time.time() - 1,))
    assert not is_open(ann) and ann.get("/api/topics").json == []    # the 30 days are over


def test_razorpay_does_not_answer(client, bank, caplog):
    ann = another(client)
    ann.post("/api/pay", json={})
    bank.broken = True
    assert ann.get("/companies").status_code == 200 and not is_open(ann)
    assert another(client, ANN | {"email": "eve@example.com"}).post("/api/pay", json={}).status_code == 502
    assert "secret" not in caplog.text
    bank.broken, bank.status, bank.paid = False, "paid", 9900
    assert is_open(ann)                                              # found again at the next visit


def test_payments_switched_off(client):
    assert another(client).post("/api/pay", json={}).status_code == 503 and client.application.test_client().post("/api/pay", json={}).status_code == 401
