"""The Tools pages, the coding tracker and the interview experiences."""
import pytest

from pipeline import tools
from test_accounts import ANN, another

STORY = {"company": "TCS", "role": "Developer", "year": 2026, "result": "Selected", "rounds": "First a test with 65 questions, then a talk about my project and SQL joins. <script>alert(1)</script>", "tips": "Learn joins."}


def test_all_tools_open(client):
    page = client.get("/tools").text
    for link, title, text, group in tools.TOOLS:
        assert f'href="{link}"' in page and client.get(link).status_code == 200, link
    assert client.get("/tools/nothing").status_code == 404


def test_texts_are_complete():
    assert all(len(pro) >= 3 and len(con) >= 3 for _, pro, con in tools.GD) and len(tools.GD) == 15
    assert len(tools.SLUGS) == sum(len(p) for _, p in tools.PROBLEMS) == 67
    assert all(url.startswith("https://") for _, _, pages in tools.LINKS for _, url in pages)


def test_tracker_is_personal(client):
    ann = another(client)
    assert client.post("/api/tracker", json={"problem": "two-sum", "done": True}).status_code == 200
    assert "1 of 67 solved" in client.get("/tools/dsa").text and "0 of 67 solved" in ann.get("/tools/dsa").text
    client.post("/api/tracker", json={"problem": "two-sum", "done": False})
    assert "0 of 67 solved" in client.get("/tools/dsa").text
    assert client.post("/api/tracker", json={"problem": "x", "done": True}).status_code == client.post("/api/tracker", json={"problem": ["x"]}).status_code == 404


def test_experiences_wait_for_the_admin(client):
    ann, ben = another(client), another(client, {"name": "Ben", "email": "ben@example.com", "password": "ben-secret"})
    assert ann.post("/api/experiences", json=STORY).status_code == 200
    assert "SQL joins" not in ben.get("/experiences").text and "waiting for the admin" in ann.get("/experiences").text
    assert ben.post("/admin/experiences/1", json={"action": "show"}).status_code == 404
    assert "SQL joins" in client.get("/admin/experiences").text
    assert client.post("/admin/experiences/1", json={"action": "x"}).status_code == 400
    assert client.post("/admin/experiences/1", json={"action": "show"}).status_code == 200
    page = ben.get("/experiences?company=TCS").text
    assert "SQL joins" in page and "<script>alert" not in page and "Ann" not in page and "ann@example.com" not in page
    assert "SQL joins" not in ben.get("/experiences?company=Zoho").text
    client.post("/admin/experiences/1", json={"action": "delete"})
    assert "SQL joins" not in ben.get("/experiences").text


@pytest.mark.parametrize("wrong", [{"company": " "}, {"role": 5}, {"rounds": "short"}, {"rounds": None}, {"tips": "x" * 2000}, {"year": 1990}, {"year": "2026"}, {"result": "Won"}])
def test_wrong_experiences(client, wrong):
    assert client.post("/api/experiences", json=STORY | wrong).status_code == 400


def test_not_too_many_at_once(client):
    ann = another(client)
    assert [ann.post("/api/experiences", json=STORY).status_code for _ in range(4)] == [200, 200, 200, 429]
