"""The front page, the free samples, the formula sheets and the resume page."""
from database import connect
from pipeline.companies import COMPANIES, count_questions, free_samples
from pipeline.sheets import sheets
from test_accounts import another


def test_front_page_for_visitors(client):
    visitor = client.application.test_client()
    page = visitor.get("/").text
    assert "₹99" in page and f"{count_questions():,}" in page and 'href="/signup"' in page and "Ohm's law" not in page
    assert 'id="setup"' in client.get("/").text and 'class="offer"' not in client.get("/").text
    assert visitor.get("/sheets").status_code == visitor.get("/resume").status_code == 302


def test_samples_are_free_but_the_rest_is_not(client):
    samples = free_samples()
    assert [name for name, _ in samples] == [c["name"] for c in COMPANIES.values()]
    for name, questions in samples:
        assert len(questions) == 3 == len({q["area"] for q in questions}), name
    ann = another(client)
    page = ann.get("/companies").text
    assert page.count("Show the solution") == 30 and "data-ids=" not in page


def test_sheets(client):
    parts = sheets()
    assert [part for part, _ in parts] == ["Aptitude formulas", "Technical formulas", "Important words"]
    titles = [title for _, topics in parts for title, _, lines in topics if lines]
    assert len(titles) == len(set(titles)) == 52 and not [t for t in titles if "|" in t or "\\" in t]
    page = client.get("/sheets").text
    assert "Percentage" in page and "deadlock" in page and client.get("/resume").status_code == 200
