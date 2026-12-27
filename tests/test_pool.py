"""The shared question pool and the questions of the companies."""
import random

import pytest

from pipeline import pool
from pipeline.companies import COMPANIES, company_questions, general_questions
from pipeline.past_types import REPORTS
from pipeline.question_sets import SUBJECTS


@pytest.mark.parametrize("name", [*COMPANIES, "general"])
def test_questions_are_complete(name):
    questions = general_questions() if name == "general" else company_questions(name)
    assert len(questions) >= 150
    for q in questions:
        assert q["question"].strip() and q["area"] in {*SUBJECTS.values(), "Interview"}, q
        if q["section"] == "mcq":
            assert len(set(q["options"])) == len(q["option_reasons"]) == 4 and 0 <= q["correct_index"] < 4 and all(q["option_reasons"]), q["question"]
    asked = [q["question"] + str(q.get("code")) + str(sorted(q.get("options", []))) for q in questions]
    assert len(set(asked)) == len(asked)


def test_every_question_of_the_pool():
    for letter, makers in pool._makers().items():
        assert len(makers) >= 10 or letter in "YM", letter             # physics and maths belong only to one company
        for i, make in enumerate(makers):
            q = make(random.Random(i))
            assert q["section"] != "mcq" or len(set(q["options"])) == len(q["options"]) == len(q["option_reasons"]) == 4, q["question"]


def test_the_set_is_the_same_after_a_restart():
    first = [q["question"] for q in company_questions("wipro")]
    company_questions.cache_clear()
    assert [q["question"] for q in company_questions("wipro")] == first


def test_types_from_past_years():
    with_types = {name for name in COMPANIES if any(q.get("past") for q in company_questions(name))}
    assert with_types == set(COMPANIES) - {"microsoft", "soliton"}          # no trustworthy reports were found for these two
    assert with_types <= set(REPORTS)
