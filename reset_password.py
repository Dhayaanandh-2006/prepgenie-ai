"""For a forgotten password. Run in the project folder:  python reset_password.py someone@example.com"""
import getpass
import sys

from werkzeug.security import generate_password_hash

from database import connect, create_tables
from routes.accounts import MIN_PASSWORD

if len(sys.argv) != 2:
    sys.exit(__doc__)
create_tables()
password = getpass.getpass("New password (it stays invisible while you type): ")
if len(password) < MIN_PASSWORD:
    sys.exit(f"Use at least {MIN_PASSWORD} letters or numbers.")
with connect() as db:
    changed = db.execute("UPDATE users SET password = ? WHERE email = ?", (generate_password_hash(password), sys.argv[1].strip().lower())).rowcount
print("The password is changed." if changed else "No account has this email.")
