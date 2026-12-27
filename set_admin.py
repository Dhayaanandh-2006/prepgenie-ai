"""Sets the login details of the admin. Run in the project folder:  python set_admin.py"""
import getpass
import re
import sys

from werkzeug.security import generate_password_hash

from database import connect, create_tables
from routes.accounts import MIN_PASSWORD, plain_phone


def save_admin(username, phone, email, password):
    username, phone, email = username.strip().lower(), plain_phone(phone.strip()), email.strip().lower()
    if not re.fullmatch(r"(?=.*[a-z])[a-z0-9._-]{3,40}", username):
        raise ValueError("The username needs 3 to 40 letters, numbers, dots or lines, and at least one letter.")
    if not re.fullmatch(r"\d{10}", phone):
        raise ValueError("The phone number needs 10 digits.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Type a correct email address.")
    if len(password) < MIN_PASSWORD:
        raise ValueError(f"The password needs at least {MIN_PASSWORD} letters or numbers.")
    with connect() as db:
        if not db.execute("UPDATE users SET username = ?, phone = ?, email = ?, password = ? WHERE is_owner = 1",
                          (username, phone, email, generate_password_hash(password))).rowcount:
            raise ValueError("Sign up on the website first. The first account is the admin.")


if __name__ == "__main__":
    create_tables()
    try:
        save_admin(input("Username: "), input("Phone number: "), input("Email: "), getpass.getpass("New password (it stays invisible while you type): "))
    except ValueError as problem:
        sys.exit(str(problem))
    print("The admin login is saved.")
