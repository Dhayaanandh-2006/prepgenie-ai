"""Switches on "Continue with Google". Run in the project folder:  python add_google.py

Get the two values at https://console.cloud.google.com/auth/clients : Create client > Web application.
Under "Authorized redirect URIs" add:  http://localhost:5000/login/google/back
"""
import sys

from dotenv import set_key

import config


def ask(name):
    return "".join(c for c in input(name) if c.isprintable()).strip()


if __name__ == "__main__":
    print(__doc__)
    number, secret = ask("Client ID: "), ask("Client secret: ")
    if not number.endswith(".apps.googleusercontent.com") or not secret:
        sys.exit("The Client ID must end with .apps.googleusercontent.com. Nothing was saved.")
    set_key(config.BASE_DIR / ".env", "GOOGLE_ID", number)
    set_key(config.BASE_DIR / ".env", "GOOGLE_SECRET", secret)
    print("Saved in .env. Restart the website: python app.py   Open it as http://localhost:5000 and try the button.")
