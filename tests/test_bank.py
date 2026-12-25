"""The built-in practice: every question must follow the rules, and all code is really run."""
import ast
import re
from pathlib import Path

import pytest

from pipeline import bank
from pipeline.bank_code import MORE_PROBLEMS, MORE_PROGRAMS
from pipeline.bank_text import ARTICLES, CHOICES, PROBLEMS, PROGRAMS
from pipeline.duplicates import pattern
from pipeline.sections import find_problem

BROWSE = Path(__file__).parent.parent / "static" / "js" / "browse.js"
TOPICS = [t for group in re.findall(r'": "([^"]+)"', BROWSE.read_text(encoding="utf-8")) for t in group.split(", ")]


@pytest.mark.parametrize("maker", [m for _, makers in bank.NUMBERS for m in makers], ids=lambda m: m.__name__)
def test_number_problems(maker):
    for _ in range(80):
        q = maker()
        full = q | {"source_number": 1}
        assert find_problem("quantitative", full, 1) is None, q
        assert find_problem("mcq", bank._as_mcq(q) | {"source_number": 1}, 1) is None, q


@pytest.mark.parametrize("words, makers", bank.TEMPLATES, ids=[w for w, _ in bank.TEMPLATES])
def test_number_templates(words, makers):
    patterns = set()
    for maker in makers:
        for _ in range(60):
            q = maker()
            assert find_problem("quantitative", q | {"source_number": 1}, 1) is None, q
            assert find_problem("mcq", bank._as_mcq(q) | {"source_number": 1}, 1) is None, q
            assert q["final_value"] >= 0 or "slope" in q["question"] or "summing" in q["question"], q
            assert "{" not in q["question"], q
        patterns.add(pattern(q))
    assert len(patterns) == len(makers)          # every line is a different kind of problem


def test_which_formula():
    for topic in ("Percentage", "Probability", "Problems on Trains", "Time and Work"):
        kind = list(bank.make(topic, "mcq", "mixed")[2])
        assert kind
        for q in kind:
            assert find_problem("mcq", q | {"source_number": 1}, 1) is None, q


def test_choices():
    for words, lines in CHOICES:
        for line in lines:
            assert line.count("|") == 5, line
            assert find_problem("mcq", bank._choice(line) | {"source_number": 1}, 1) is None, line


def test_programs_run():
    for words, programs in PROGRAMS + MORE_PROGRAMS:
        for program in programs:
            q = bank._program(*program)
            assert q["answer"] and q["trace"], q
            assert find_problem("output", q | {"source_number": 1}, 1) is None, q


def test_known_outputs():
    assert bank.run_program("a = [1]\nb = a\nb.append(2)\nprint(a)")[0] == "[1, 2]"
    assert bank.run_program("x = 1\nx = x + 1\nprint(x)")[1][1]["values"] == "x=2"


def test_solutions_pass_their_examples():
    for words, problems in PROBLEMS + MORE_PROBLEMS:
        for p in problems:
            names = {}
            exec(p["solution"], names)
            function = names[re.match(r"def (\w+)", p["solution"])[1]]
            for example in p["examples"]:
                arguments = ast.literal_eval("[" + example["input"] + "]")
                assert function(*arguments) == ast.literal_eval(example["output"]), p["question"]


@pytest.mark.parametrize("topic", TOPICS)
def test_every_topic_in_the_browser_has_something(topic):
    """Topics that skip Wikipedia must have built-in questions."""
    if ARTICLES.get(bank.clean(topic)) == "":
        assert any(list(kind) for kind in bank.make(topic, "mcq", "mixed"))
