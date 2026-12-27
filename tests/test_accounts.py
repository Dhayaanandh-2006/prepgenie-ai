"""Sign up, log in, and that people do not see each other's progress."""
import sqlite3

import config
from database import connect

ANN = {"name": "Ann", "email": "ann@example.com", "password": "ann-secret"}


def another(client, person=ANN):
    """A second browser, logged in as a new person."""
    browser = client.application.test_client()
    assert browser.post("/api/signup", json=person).status_code == 200
    return browser


def test_visitors_must_log_in(client):
    visitor = client.application.test_client()
    for page in ("/profile", "/code?list=2", "/members", "/members.csv", "/companies/zoho", "/nothing"):
        reply = visitor.get(page)
        assert reply.status_code == 302 and reply.location.startswith("/login?next=/")
    assert visitor.get("/code?list=2").location == "/login?next=/code%3Flist%3D2"
    assert visitor.get("/api/topics").status_code == 401 and visitor.post("/api/run", json={}).status_code == 401
    assert "Mock test" not in visitor.get("/login").text and visitor.get("/signup").status_code == 200
    assert visitor.get("/static/js/common.js").status_code == 200


def test_sign_up_log_out_and_log_in(client):
    ann = another(client)
    assert ann.get("/").status_code == 200 and ann.get("/login").location == "/"
    assert ann.post("/api/logout", json={}).status_code == 200 and ann.get("/plan").status_code == 302
    assert ann.post("/api/login", json={"email": "ann@example.com", "password": "wrong"}).status_code == 400
    assert ann.post("/api/login", json={"email": " ANN@example.com ", "password": "ann-secret"}).status_code == 200
    assert ann.get("/").status_code == 200
    cookie = ann.post("/api/login", json=ANN).headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    with connect() as db:
        assert "ann-secret" not in str([tuple(r) for r in db.execute("SELECT * FROM users")])


def test_wrong_sign_ups(client):
    visitor = client.application.test_client()
    for change in ({"name": " "}, {"email": "ann"}, {"password": "short"}, {"password": 12345678}, {"name": None}):
        assert visitor.post("/api/signup", json=ANN | change).status_code == 400
    assert visitor.post("/api/signup", json=ANN | {"email": "TEST@example.com"}).status_code == 409      # already there
    assert visitor.post("/api/signup", data=ANN).status_code == 415                                   # a form from another website
    assert visitor.get("/plan").status_code == 302


def test_too_many_wrong_passwords(client):
    another(client)
    visitor = client.application.test_client()
    for _ in range(5):
        assert visitor.post("/api/login", json=ANN | {"password": "guess"}).status_code == 400
    assert visitor.post("/api/login", json=ANN).status_code == 429
    assert visitor.post("/api/login", json={"email": "test@example.com", "password": "long enough"}).status_code == 200


def test_no_members_page(client):
    assert client.get("/members").status_code == client.get("/members.csv").status_code == 404
    assert "/members" not in client.get("/").text


def test_admin_logs_in_with_any_name(client):
    from set_admin import save_admin
    another(client)
    save_admin("Boss", "+91 98765 43210", "Boss@example.com", "boss-secret")
    visitor = client.application.test_client()
    for name in ("boss", " BOSS ", "admin", "Admin", "9876543210", "+91 98765-43210", "09876543210", "boss@example.com"):
        reply = visitor.post("/api/login", json={"email": name, "password": "boss-secret"})
        assert reply.status_code == 200, name
    assert visitor.post("/api/login", json=ANN).status_code == 200
    for name in ("", "None", "0", "test@example.com"):                                        # the old email is replaced
        assert visitor.post("/api/login", json={"email": name, "password": "boss-secret"}).status_code == 400
    for name in ("boss", "9876543210", "boss@example.com", "boss", "boss"):                   # all names share the 5 tries
        assert visitor.post("/api/login", json={"email": name, "password": "guess"}).status_code == 400
    assert visitor.post("/api/login", json={"email": "9876543210", "password": "boss-secret"}).status_code == 429
    with connect() as db:
        assert "boss-secret" not in str([tuple(r) for r in db.execute("SELECT * FROM users")])
        assert db.execute("SELECT SUM(is_owner) FROM users").fetchone()[0] == 1


def test_progress_is_personal(client, make):
    topic = client.get(f"/api/topics/{make(sections=['mcq'], count=2)['topic_id']}").json
    q, ann = topic["questions"][0]["id"], another(client)
    client.post(f"/api/questions/{q}/attempt", json={"correct": False})
    client.post(f"/api/questions/{q}/bookmark", json={"saved": True})
    mine, hers = client.get("/api/progress").json, ann.get("/api/progress").json
    assert (mine["attempts"], len(mine["retry"]), len(mine["bookmarks"])) == (1, 1, 1)
    assert (hers["attempts"], len(hers["retry"]), len(hers["bookmarks"])) == (0, 0, 0)
    assert client.get("/api/weak-topics").json["attempts"] == 1 and ann.get("/api/weak-topics").json["attempts"] == 0
    ann.post(f"/api/questions/{q}/bookmark", json={"saved": False})
    assert len(client.get("/api/progress").json["bookmarks"]) == 1
    mock = client.post("/api/mocks", json={"count": 1, "minutes": 5}).json["id"]
    assert ann.post(f"/api/mocks/{mock}/submit", json={"answers": {}}).status_code == 404
    assert client.post(f"/api/mocks/{mock}/submit", json={"answers": {}}).status_code == 200


def test_old_database_belongs_to_the_owner(monkeypatch, tmp_path):
    """A database from before the login keeps its answers and bookmarks."""
    from app import create_app
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "old.db"))
    db = sqlite3.connect(config.DB_PATH)
    db.executescript("""
        CREATE TABLE topics (id INTEGER PRIMARY KEY, name TEXT, key TEXT UNIQUE, explanation TEXT, formulas TEXT, key_points TEXT, opened_at TEXT);
        CREATE TABLE questions (id INTEGER PRIMARY KEY, topic_id INTEGER, source_id INTEGER, section TEXT, difficulty TEXT, question TEXT, data TEXT,
                                bookmarked INTEGER DEFAULT 0, reported INTEGER DEFAULT 0, report_reason TEXT);
        CREATE TABLE attempts (id INTEGER PRIMARY KEY, question_id INTEGER, correct INTEGER, mode TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE mocks (id INTEGER PRIMARY KEY, question_ids TEXT, minutes INTEGER, created_at TEXT, submitted_at TEXT);
        INSERT INTO topics VALUES (1, 'T', 't', '', '[]', '[]', '');
        INSERT INTO questions (id, topic_id, section, difficulty, question, data, bookmarked) VALUES (1, 1, 'theory', 'easy', 'Q', '{"answer": "x"}', 1);
        INSERT INTO attempts (question_id, correct, mode) VALUES (1, 1, 'practice');""")
    db.close()
    app = create_app()
    create_app()                                            # starting a second time changes nothing
    owner = app.test_client()
    owner.post("/api/signup", json=ANN)
    ben = another(owner, ANN | {"email": "ben@example.com"})
    for person, count in ((owner, 1), (ben, 0)):
        progress = person.get("/api/progress").json
        assert progress["attempts"] == len(progress["bookmarks"]) == count
