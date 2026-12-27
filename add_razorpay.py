"""Connects the paid Companies section to Razorpay. Get the two keys at https://dashboard.razorpay.com (Account & Settings > API Keys),
then run:  python add_razorpay.py"""
import sys

import requests
from dotenv import set_key

import config


def ask(name):
    return "".join(c for c in input(name) if c.isprintable()).strip()


if __name__ == "__main__":
    print("Paste with the RIGHT mouse button. Never show the Key Secret to anyone.")
    key, secret = ask("Key ID (starts with rzp_): "), ask("Key Secret: ")
    if not key.startswith(("rzp_test_", "rzp_live_")) or not secret:
        sys.exit("The Key ID must start with rzp_test_ or rzp_live_. Nothing was saved.")
    try:
        reply = requests.get("https://api.razorpay.com/v1/payment_links/?count=1", auth=(key, secret), timeout=30)
    except requests.RequestException:
        sys.exit("There is no internet connection, or Razorpay does not answer. Nothing was saved.")
    if not reply.ok:
        sys.exit("Razorpay says the keys are wrong. Nothing was saved." if reply.status_code == 401 else f"Razorpay answered with error {reply.status_code}. Nothing was saved.")
    for name, value in (("RAZORPAY_KEY_ID", key), ("RAZORPAY_KEY_SECRET", secret)):
        set_key(config.BASE_DIR / ".env", name, value)
    print("TEST mode: no real money moves." if key.startswith("rzp_test_") else "LIVE mode: students pay real money.")
    print("Saved in .env. Restart the website: python app.py")
