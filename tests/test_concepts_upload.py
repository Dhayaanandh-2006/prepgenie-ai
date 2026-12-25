"""Concept questions, the limit on one style, and uploading your own questions."""
import random

import pytest

from ai.web_only import WebOnly
from pipeline import bank, bank_concepts
from pipeline.sections import SECTIONS, find_problem
from pipeline.upload import read_upload

TOPICS = ["c program", "C++", "C#", "Java Strings", "Python lists", "SQL Joins", "Deadlock", "OSI Model", "Inheritance", "Stack", "Recursion", "Logic Gates"]


@pytest.mark.parametrize("topic", TOPICS)
def test_concepts_follow_the_rules(topic):
    for _ in range(5):
        for section in SECTIONS:
            for kind in bank_concepts.make(bank.clean(topic), section, bank._choice):
                for q in kind:
                    assert find_problem(section, {"difficulty": "easy", **q, "source_number": 1}, 1) is None, q


@pytest.mark.parametrize("topic", TOPICS)
def test_eight_questions_have_many_styles(topic):
    made = WebOnly().write_questions(topic, "mcq", "mixed", 8, [], [])
    assert len(made) == 8
    assert len({" ".join(q["question"].split()[:4]) for q in made}) >= 5


def test_one_test_covers_many_terms():
    for _ in range(10):
        kinds = bank_concepts.make("c program", "mcq", bank._choice)
        first = [next(kinds[i])["question"] for i in (1, 3, 5, 6)]        # these four kinds share the list of terms
        terms = [t for t, _ in bank_concepts.find("c program")["="] if t != "pointer"]
        assert all(sum(f"{t}" in q for q in first) <= 1 for t in terms if len(t) > 7 and not t.startswith("struct"))


def test_c_is_not_c_sharp():
    find = lambda t: bank_concepts.find(bank.clean(t))
    assert any(t == "malloc()" for t, _ in find("Pointers in C")["="])
    assert any(t == "CLR" for t, _ in find("C#")["="])
    assert any(t == "template" for t, _ in find("C++ Templates")["="])
    assert find("Percentage") is None and find("Bar graph") is None


def test_statements_and_matches_are_right():
    pairs = bank_concepts.find("java")["="]
    meaning = dict(pairs)
    for _ in range(20):
        for q in bank_concepts._statements(pairs):
            truth = [m == meaning[t] for t, m in (line.split(": ", 1)[1].strip("“.").split("” means ") for line in q["question"].split("\n")[1:])]
            assert q["options"][q["correct_index"]] == {(True, False): "Only statement 1 is true", (False, True): "Only statement 2 is true",
                                                        (True, True): "Both statements are true", (False, False): "Both statements are false"}[tuple(truth)]
        for q in bank_concepts._match(pairs):
            lines = dict(line.split(". ", 1) for line in q["question"].split("\n")[1:])
            for pair in q["options"][q["correct_index"]].split(", "):
                number, letter = pair.split("-")
                assert lines[letter].lower() == meaning[lines[number]].lower()


def test_one_style_cannot_fill_the_list():
    words = ["compiler", "memory", "program", "pointer", "variable", "function"]
    facts = [f"The {a} uses the {b} in step {n} when the {c} is ready for work." for n, (a, b, c) in
             enumerate(random.Random(1).sample([(a, b, c) for a in words for b in words for c in words if len({a, b, c}) == 3], 30))]
    made = WebOnly().write_questions("zebra", "mcq", "mixed", 8, [{"title": "x", "facts": facts}], [])
    assert sum(q["question"].startswith("Which word completes") for q in made) <= 2


TEXT = """Q1. Which loop runs at least once?
A) for
B) while
C) do while
D) none
Answer: C
Explanation: It checks at the end.

2. What does this print?
int a = 1;

printf("%d", a);
A) 0
B) 1
C) 2
D) 3
Ans: 1
Difficulty: easy

3) C was made at Bell Labs.
Answer: True

Q4: A ____ stores an address.
Answer: pointer

5. A car goes 80 km in 2 hours. Find its speed.
Answer: 40 km/h

6. What is a compiler?
Answer: A program that turns source code
into machine code.

Q7. No answer here
A) x
B) y

Q8. Too few options
A) x
B) y
Answer: A
"""


def test_plain_text():
    questions, problems = read_upload(TEXT)
    assert [q["section"] for q in questions] == ["mcq", "mcq", "truefalse", "blanks", "quantitative", "theory"]
    assert questions[0]["correct_index"] == 2 and questions[0]["option_reasons"][2] == "It checks at the end."
    assert questions[1]["correct_index"] == 1 and 'printf("%d", a);' in questions[1]["question"] and questions[1]["difficulty"] == "easy"
    assert questions[4]["final_value"] == 40 and questions[4]["unit"] == "km/h"
    assert questions[5]["answer"].endswith("machine code.")
    assert len(problems) == 2 and "Answer:" in problems[0] and "4 different options" in problems[1]


def test_csv_json_and_copied_page():
    csv = 'Question,Option A,Option B,Option C,Option D,Answer\n"1, 2, ?",3,4,5,6,A\nSky is blue,,,,,TRUE\n'
    assert [q["section"] for q in read_upload(csv)[0]] == ["mcq", "truefalse"]
    assert read_upload('[{"question": "x?", "options": ["a1","b1","c1","d1"], "answer": "c1"}]')[0][0]["correct_index"] == 2
    copied = "Q22\nMCQ\nmedium\nPick one.\n\n\nA) p\n\nB) q\n\nC) r\n\nD) s\nAnswer: B\nView Answer\n☆ Bookmark\nReport wrong answer\nQ23\nMCQ\nhard\nPick two."
    questions, problems = read_upload(copied)
    assert questions[0]["question"] == "Pick one." and questions[0]["correct_index"] == 1 and len(problems) == 1


def test_upload_and_practise(client, make, ai):
    body = {"topic": "My C notes", "text": TEXT}
    assert len(client.post("/api/upload", json=body).json["questions"]) == 6
    assert client.get("/api/topics").json == []                         # checking saves nothing
    done = client.post("/api/upload", json=body | {"save": True}).json
    assert done["saved"] == 6
    assert client.post("/api/upload", json=body | {"save": True}).json == {"topic_id": done["topic_id"], "saved": 0, "repeated": 6}
    topic = client.get(f"/api/topics/{done['topic_id']}").json
    assert len(topic["questions"]) == 6 and topic["questions"][0]["source_title"] == "Your upload"
    speed = next(q for q in topic["questions"] if q["section"] == "quantitative")
    assert client.post(f"/api/questions/{speed['id']}/answer", json={"given": "40"}).json["was_correct"] is True
    assert len(client.post("/api/mocks", json={"topic_id": None, "count": 50, "minutes": 5}).json["questions"]) == 6
    # Generating later keeps the uploads, adds sources, and shows the AI the student's style.
    make(topic="My C notes", sections=["mcq"], more=True)
    after = client.get(f"/api/topics/{done['topic_id']}").json
    assert after["sources"] and len(after["questions"]) > 6
    assert any("Which loop runs at least once?" in p and "Copy the style" in p for _, p in ai.prompts)


def test_bad_uploads(client):
    for body in ({"topic": "x y", "text": ""}, {"topic": "x y", "text": 5}, {"topic": "", "text": TEXT, "save": True}, {"topic": "x y", "text": "hello", "save": True}):
        assert client.post("/api/upload", json=body).status_code == 400
    assert client.get("/upload").status_code == 200
