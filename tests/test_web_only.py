"""The "web" option: no AI, questions are built from sentences on pages."""
import pytest

from ai import web_pages
from ai.errors import BadOutput
from ai.web_only import WebOnly, _term, is_clear, pick_facts
from database import connect
from pipeline import jobs
from pipeline.duplicates import pattern
from pipeline.sections import SECTIONS, find_problem

PAGE = """Menu
A stack is a linear data structure that follows the last in first out principle.[1]
A queue is a linear data structure that follows the first in first out principle.
Overflow is an error that happens when a program adds an element to a full stack.
A stack stores every element in memory and removes the newest element first.
The compiler uses a stack to store the memory address of each function call.
An array is a structure that stores each element in continuous memory addresses.
Recursion is a method where a program calls itself and fills the stack with frames.
Click here to subscribe to our stack tutorial and get the best program notes today.
"""


@pytest.fixture
def web(ai, monkeypatch):
    monkeypatch.setattr(web_pages, "search", lambda topic: [
        {"title": "Stacks", "url": "https://example.org/a"}, {"title": "Empty", "url": "https://example.org/b"}])
    def blocked(topic):
        raise RuntimeError("blocked")      # one failed search must not stop the job
    monkeypatch.setattr(web_pages, "search_wikipedia", blocked)
    monkeypatch.setattr(web_pages, "read_page", lambda url: PAGE if url.endswith("a") else "")
    monkeypatch.setattr(jobs, "get_ai", WebOnly)


def test_facts_are_clean():
    facts = pick_facts("stack", PAGE)
    assert len(facts) == 7
    assert not any("[1]" in f or "Click" in f for f in facts)


@pytest.mark.parametrize("section", ["mcq", "theory", "blanks", "truefalse", "long", "interview", "assertion"])
def test_questions_follow_the_rules(section):
    sources = [{"title": "Stacks", "facts": pick_facts("stack", PAGE)}]
    for _ in range(30):                     # the makers pick at random
        for q in WebOnly().write_questions("stack", section, "easy", 3, sources, []):
            assert find_problem(section, q | {"source_number": q["source_number"] or 1}, 1) is None
            if section == "truefalse" and q["source_number"]:
                assert q["correct"] == (q["question"] in sources[0]["facts"])


def test_whole_job(web, make, client):
    job = make(topic="Stack")
    assert job["stage"] == "ready", job
    topic = client.get(f"/api/topics/{job['topic_id']}").json
    made = {q["section"] for q in topic["questions"]}
    assert made >= {"mcq", "quantitative", "theory", "long", "interview", "output", "coding", "blanks", "truefalse", "assertion"} - {"quantitative"}
    assert topic["hidden"] == []


@pytest.mark.parametrize("topic", ["Probability", "Percentage", "Binary Search", "Blood Relations", "Stack"])
def test_no_kind_of_question_comes_back(topic):
    """Ask again and again. Inside one section, no question may be an old one with new numbers."""
    sources = [{"title": "Stacks", "facts": pick_facts("stack", PAGE)}]
    old = []
    for _ in range(3):
        for section in SECTIONS:
            try:
                made = WebOnly().write_questions(topic, section, "mixed", 4, sources, old)
            except BadOutput:
                continue                   # no ideas left
            for q in made:
                assert find_problem(section, q | {"source_number": 1}, 1) is None, q
            old += [q | {"section": section} for q in made]
    marks = [(q["section"], pattern(q)) for q in old]
    assert len(marks) == len(set(marks))


def test_first_test_mixes_kinds():
    """The first questions of a topic share no pattern, not even between MCQ and Quantitative."""
    old = []
    for section in ("mcq", "quantitative"):
        made = WebOnly().write_questions("Probability", section, "mixed", 4, [], old)
        assert len(made) == 4
        old += [q | {"section": section} for q in made]
    assert len({pattern(q) for q in old}) == 8


@pytest.mark.parametrize("bad", [
    "Let be a probability space with a finite number of outcomes in the set.",
    "The mean is the total of all values divided by , where is the number of values.",
    "A candidate is a person who should learn this topic before the written test.",
    "The number of days is the total work divided by the work of A, B and C and P.F.",
])
def test_broken_sentences_are_skipped(bad):
    assert not is_clear(bad)


def test_bad_terms_are_skipped():
    for fact in ("Magnetic resistance that is the opposition of a magnetic circuit to a field.",
                 "Any probability distribution is a function that gives the chance of each result.",
                 "A simple example is the tossing of a fair coin with two equal results."):
        assert _term(fact) is None, fact


def test_true_and_false_are_mixed():
    sources = [{"title": "Stacks", "facts": pick_facts("stack", PAGE)}]
    for _ in range(20):
        made = WebOnly().write_questions("stack", "truefalse", "mixed", 4, sources, [])
        assert {q["correct"] for q in made} == {True, False}


def test_topic_page_hides_copies(web, make, client):
    """Old topics hold copies with other numbers: show one, keep a bookmarked one, delete nothing."""
    topic_id = make(topic="Stack", sections=["theory"])["topic_id"]
    before = len(client.get(f"/api/topics/{topic_id}").json["questions"])
    with connect() as db:
        for number, mark in ((3, 0), (4, 1), (5, 0)):
            db.execute("INSERT INTO questions (topic_id, section, difficulty, question, data) VALUES (?, 'theory', 'easy', ?, '{\"answer\": \"x\"}')",
                       (topic_id, f"A bag has {number} red balls. Explain."))
            if mark:
                db.execute("INSERT INTO bookmarks SELECT 1, MAX(id) FROM questions")
    shown = client.get(f"/api/topics/{topic_id}").json["questions"]
    assert len(shown) == before + 1 and [q["question"] for q in shown if "bag" in q["question"]] == ["A bag has 4 red balls. Explain."]
    assert client.get("/api/topics").json[0]["questions"] == len(shown)
