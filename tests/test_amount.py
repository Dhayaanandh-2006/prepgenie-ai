"""One number for all questions together: "How many questions?" on the home page."""
import html
import re

import pytest

from pipeline import jobs
from pipeline.sections import ABOUT, SECTIONS

MIX = ["mcq", "quantitative", "theory", "interview", "truefalse"]


@pytest.fixture
def wanted(monkeypatch):
    """What the job asks for, without writing questions."""
    asked = {}
    monkeypatch.setattr(jobs, "_make_section", lambda ai, job, topic_id, topic, section, difficulty, count: asked.update({section: count}))
    return asked


def test_total_is_shared_between_the_kinds(make, wanted):
    make(sections=MIX, total=17)
    assert sum(wanted.values()) == 17 and max(wanted.values()) - min(wanted.values()) == 1


def test_small_total_uses_fewer_kinds(make, wanted):
    job = make(sections=MIX, total=3)
    assert sum(wanted.values()) == 3 and job["total"] == job["done"] == 3


def test_kinds_that_do_not_suit_give_their_share_to_the_others(make, wanted):
    from database import connect
    make(sections=["mcq"], total=1)
    with connect() as db:
        db.execute("UPDATE section_info SET suitable = section IN ('mcq', 'theory')")
    wanted.clear()
    make(sections=MIX, total=10, more=True)
    assert wanted == {"mcq": 5, "theory": 5}


def test_no_kind_suits(make, wanted):
    from database import connect
    make(sections=["mcq"], total=1)
    with connect() as db:
        db.execute("UPDATE section_info SET suitable = 0")
    job = make(sections=["coding"], total=4, more=True)
    assert job["stage"] == "error" and "do not suit" in job["message"] and not JOB_ERROR.search(job["message"])


JOB_ERROR = re.compile("terminal|Traceback")


def test_saved_questions_count(make, monkeypatch):
    make(sections=["mcq", "theory"], count=1)
    assert make(sections=["mcq", "theory"], total=2)["job_id"] is None          # enough are saved: opens at once
    asked = {}
    monkeypatch.setattr(jobs, "_make_section", lambda ai, job, topic_id, topic, section, difficulty, count: asked.update({section: count}))
    make(sections=["mcq", "theory"], total=8)
    assert sum(asked.values()) == 6                                             # only the missing ones are made


def test_bad_totals(client):
    good = dict(topic="Probability", difficulty="easy", sections=["mcq"])
    for total in (0, 9, 41, "5", None, 2.5, True):                              # one kind: 8 at most
        assert client.post("/api/generate", json=good | {"total": total}).status_code == 400, total


def test_home_page(client):
    page = client.get("/").text
    assert set(ABOUT) == set(SECTIONS)
    assert "How many questions?" in page and all(f"<strong>{html.escape(s['name'])}</strong>" in page for s in SECTIONS.values()) and "Stays on this computer" not in page
    videos = re.findall(r'src="/static/(video/tutorial-[^"?]+)', page)
    assert len(videos) == 8 and all(client.get("/static/" + v).status_code == 200 for v in videos)
    assert all(client.get("/static/" + v).status_code == 200 for v in re.findall(r'poster="/static/([^"?]+)', page))
