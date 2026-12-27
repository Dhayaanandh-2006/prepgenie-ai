"""The paid Companies section: who may see it, and paying with Razorpay.

A student pays on a page of Razorpay, so no card or UPI details ever reach this website. We never trust the
address the student comes back with. We always ask Razorpay itself if the money has arrived.
"""
import logging
import time
import uuid

import requests
from flask import Blueprint, abort, g, has_request_context, jsonify, redirect, request

import config
from database import connect
from pipeline.companies import COMPANIES
from routes.helpers import json_body

payment_routes = Blueprint("payments", __name__)
RAZORPAY = "https://api.razorpay.com/v1/payment_links"
COMPANY_TOPICS = {" ".join(c["topic"].lower().split()) for c in COMPANIES.values()}
OPEN_FOR = 24 * 3600                         # a payment page works for one day
LOOK_BACK = 7 * 24 * 3600                    # payments of the last week are checked again


def has_access(user):
    """The admin always, the others while their paid days last."""
    return bool(user) and bool(user["is_owner"] or (user["companies_until"] or 0) > time.time())


def may_see(topic_key):
    """Used inside the SQL queries, so every page and every list has the same lock."""
    return int(topic_key not in COMPANY_TOPICS or not has_request_context() or has_access(g.get("user")))


def ready():
    return bool(config.RAZORPAY_KEY_ID and config.RAZORPAY_KEY_SECRET)


def _razorpay(method, address="", **more):
    reply = requests.request(method, RAZORPAY + address, auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET), timeout=(5, 12), **more)
    reply.raise_for_status()
    return reply.json()


@payment_routes.post("/api/pay")
def pay():
    json_body()                              # only JSON is accepted, so another website cannot start a payment
    if not ready():
        abort(503, "Payments are not switched on yet. Please try again later.")
    price, now = config.COMPANIES_PRICE * 100, int(time.time())          # Razorpay counts in paise
    with connect() as db:                    # a second click opens the same payment page
        old = db.execute("SELECT url FROM payments WHERE user_id = me() AND status = 'created' AND amount = ? AND created_at > ? ORDER BY id DESC",
                         (price, now - OPEN_FOR + 3600)).fetchone()
    if old:
        return jsonify(url=old["url"])
    try:
        link = _razorpay("POST", "/", json={
            "amount": price, "currency": "INR", "reference_id": uuid.uuid4().hex, "expire_by": now + OPEN_FOR,
            "description": f"PrepGenie AI: all companies for {config.COMPANIES_DAYS} days",
            "callback_url": request.host_url + "pay/done", "callback_method": "get"})
        address, number = link["short_url"], link["id"]
    except (requests.RequestException, ValueError, KeyError) as error:
        logging.getLogger(__name__).warning("Razorpay did not make a payment page: %s", _status(error))
        abort(502, "The payment page could not be opened. No money was taken. Please try again in a minute.")
    with connect() as db:
        db.execute("INSERT INTO payments (user_id, link_id, url, amount, days, status, created_at) VALUES (me(), ?, ?, ?, ?, 'created', ?)",
                   (number, address, price, config.COMPANIES_DAYS, now))
    return jsonify(url=address)


@payment_routes.get("/pay/done")
def done():
    check_payments()
    return redirect("/companies")


def check_payments():
    """Asks Razorpay about the open payments of this person, and opens the companies for those that are paid."""
    if not ready():
        return
    with connect() as db:
        waiting = db.execute("SELECT id, link_id, amount, days FROM payments WHERE user_id = me() AND status = 'created' AND created_at > ? ORDER BY id DESC LIMIT 3",
                             (time.time() - LOOK_BACK,)).fetchall()
    for payment in waiting:
        try:
            link = _razorpay("GET", "/" + payment["link_id"])
        except (requests.RequestException, ValueError) as error:
            logging.getLogger(__name__).warning("Razorpay could not be asked about a payment: %s", _status(error))
            return
        if link.get("status") == "paid" and link.get("currency") == "INR" and link.get("amount_paid", 0) >= payment["amount"]:
            _open(payment)
        elif link.get("status") in ("expired", "cancelled"):
            with connect() as db:
                db.execute("UPDATE payments SET status = ? WHERE id = ? AND status = 'created'", (link["status"], payment["id"]))


def _open(payment):
    with connect() as db:                    # changing the status first means one payment can never count twice
        if db.execute("UPDATE payments SET status = 'paid', paid_at = ? WHERE id = ? AND status = 'created'", (time.time(), payment["id"])).rowcount:
            db.execute("UPDATE users SET companies_until = MAX(COALESCE(companies_until, 0), ?) + ? WHERE id = me()", (time.time(), payment["days"] * 86400))
            g.user = db.execute("SELECT id, name, email, is_owner, companies_until FROM users WHERE id = me()").fetchone()


def _status(error):                          # never the whole error: it could hold the keys
    return getattr(getattr(error, "response", None), "status_code", None) or type(error).__name__
