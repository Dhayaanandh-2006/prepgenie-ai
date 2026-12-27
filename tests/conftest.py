import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import config
from fake_ai import FakeAI
from pipeline import jobs


@pytest.fixture
def ai(monkeypatch, tmp_path):
    """Every test gets a new empty database and the pretend AI."""
    fake = FakeAI(unsuitable=("coding",))
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(jobs, "get_ai", lambda: fake)
    monkeypatch.setattr(config, "RAZORPAY_KEY_ID", "")       # no test asks the real Razorpay
    monkeypatch.setattr(config, "SMART_AI_KEY", "")          # no test asks the real AI on the internet
    monkeypatch.setattr(config, "GOOGLE_ID", "")             # no test asks the real Google
    monkeypatch.setattr(config, "MAIL_USER", "")             # no test sends a real mail
    monkeypatch.setattr(config, "VOICE_FOLDER", str(tmp_path))      # no test loads the big voice files
    jobs.JOBS.clear()
    return fake


@pytest.fixture
def client(ai):
    from app import create_app
    from routes.accounts import wrong_tries
    wrong_tries.clear()
    client = create_app().test_client()
    assert client.post("/api/signup", json={"name": "Test Person", "email": "test@example.com", "password": "long enough"}).status_code == 200
    return client


@pytest.fixture
def make(client):
    """Generate questions and wait until the job ends."""
    def run(**changes):
        from pipeline.sections import SECTIONS
        body = dict(topic="Ohm's law", difficulty="mixed", sections=list(SECTIONS), count=3) | changes
        reply = client.post("/api/generate", json=body)
        assert reply.status_code == 200, reply.json
        if not reply.json["job_id"]:
            return reply.json
        for _ in range(1500):
            job = client.get("/api/jobs/" + reply.json["job_id"]).json
            if job["stage"] in ("ready", "error"):
                return job
            time.sleep(0.02)
        raise AssertionError("The job never finished")
    return run
