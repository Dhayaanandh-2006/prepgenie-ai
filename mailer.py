"""Sends the sign-up codes by email. "python add_mail.py" saves the mail address and its app password in .env."""
import smtplib
import ssl
from email.message import EmailMessage

import config


def ready():
    return bool(config.MAIL_USER and config.MAIL_PASSWORD)


def send(to, subject, text):
    """Raises OSError (smtplib errors are also OSErrors) if the mail could not be sent."""
    mail = EmailMessage()
    mail["From"], mail["To"], mail["Subject"] = f"PrepGenie AI <{config.MAIL_USER}>", to, subject
    mail.set_content(text)
    with smtplib.SMTP_SSL(config.MAIL_HOST, 465, timeout=15, context=ssl.create_default_context()) as server:
        server.login(config.MAIL_USER, config.MAIL_PASSWORD)
        server.send_message(mail)
