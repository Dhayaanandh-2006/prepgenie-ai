"""Switches on the sign-up codes by email. Run in the project folder:  python add_mail.py

You need a Gmail account with 2-Step Verification. Make an app password at https://myaccount.google.com/apppasswords
An app password has 16 letters. It is not your normal Gmail password.
"""
import getpass
import smtplib
import sys

from dotenv import set_key

import config
import mailer

if __name__ == "__main__":
    print(__doc__)
    config.MAIL_USER = input("Gmail address that sends the codes: ").strip()
    config.MAIL_PASSWORD = "".join(getpass.getpass("App password (it stays invisible while you type or paste): ").split())
    if not mailer.ready():
        sys.exit("The address or the password is missing. Nothing was saved.")
    try:
        mailer.send(config.MAIL_USER, "PrepGenie AI can send mails", "This is the test mail. New students now get a code by email when they sign up.")
    except smtplib.SMTPAuthenticationError:
        sys.exit("Gmail did not accept it. Use an app password, not your normal password. Nothing was saved.")
    except OSError:
        sys.exit("Gmail could not be reached. Check the internet and try again. Nothing was saved.")
    env = config.BASE_DIR / ".env"
    set_key(env, "MAIL_USER", config.MAIL_USER)
    set_key(env, "MAIL_PASSWORD", config.MAIL_PASSWORD)
    print("It works. A test mail is in your inbox. Restart the website: python app.py")
