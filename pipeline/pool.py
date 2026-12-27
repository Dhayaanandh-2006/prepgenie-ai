"""Shared practice questions. deal() gives each company its own share: other questions if there are enough, and always its own numbers.

The same company gets the same questions every time, so a set that is already saved does not grow by copies.
"""
import random
import re
from functools import lru_cache

from pipeline import bank, bank_code, bank_concepts, bank_text, pool_text
from pipeline.bank_numbers import read_templates
from pipeline.duplicates import SAME, full_text, pattern, similarity
from pipeline.past_types import QUESTIONS
from pipeline.question_sets import SUBJECTS, c_program

ENGLISH = ("synonym", "antonym", "tense", "agreement", "preposition", "voice", "indirect", "reading")
# Number problems that do not belong to "Numbers": first word of the topic -> letter of the subject
OTHER_NUMBERS = {"ohm": "C", "kirchhoff": "C", "transformer": "C", "operational": "C", "binary": "D", "graph": "D", "^arrays?$": "D", "subnet": "W", "paging": "S", "process": "S",
                 "probability": "A"}
CONCEPTS = [("sql", "Q"), ("operating system", "S"), ("computer network", "W"), ("oops", "P"), ("data structure", "D"), ("algorithm", "D"), ("c language", "P"), ("java", "P"), ("python", "P"), ("ohm", "C")]


def _mcq(level, question, right, wrong, why, rng, wrong_why=None):
    options = [(right, why)] + [(w, wrong_why[i] if wrong_why else f"The answer is {right}. {why}") for i, w in enumerate(wrong)]
    rng.shuffle(options)
    return {"section": "mcq", "difficulty": level, "question": question, "options": [o for o, _ in options],
            "correct_index": [o for o, _ in options].index(right), "option_reasons": [r for _, r in options]}


def _line(level, line):
    question, right, *wrong, why = [part.strip() for part in line.split("|")]
    return lambda rng: _mcq(level, question, right, wrong, why, rng)


def _number(maker):
    """A number problem. Half of them get four options, like in most online tests."""
    def make(rng):
        q = maker(rng=rng)
        right, unit = q["final_value"], q["unit"]
        if rng.random() < .5 or abs(right) >= 1e6 or right <= 0:
            return q | {"section": "quantitative"}
        whole = right == int(right)
        near = [right * f for f in (.5, .75, .8, .9, 1.1, 1.2, 1.25, 1.5, 2)] + ([right + d for d in (-2, -1, 1, 2)] if whole else [])
        near = {round(v) if whole else round(v, 2 if right >= 1 else 4) for v in near} - {right, 0}
        if "robability" in q["question"]:
            near = {v for v in near if v < 1}
        if len(near) < 3:
            return q | {"section": "quantitative"}
        text = lambda v: f"{v:g} {unit}".strip() if abs(v) < 1e6 else f"{v:.0f} {unit}".strip()
        wrong = [text(v) for v in rng.sample(sorted(near), 3)]
        if len({text(right), *wrong}) < 4:
            return q | {"section": "quantitative"}
        return _mcq(q["difficulty"], q["question"], text(right), wrong, "\n".join([q["formula"], *q["steps"]]), rng, [f"The working gives {text(right)}."] * 3)
    return make


def _term(pairs, i, ask_term):
    """“What is X?” or “Which word means …?”, with three other lines of the same list as wrong options."""
    term, meaning = pairs[i]
    def make(rng):
        others = rng.sample([p for p in pairs if p[0] != term], 3)
        big = meaning[0].upper() + meaning[1:]
        if ask_term:
            return _mcq("easy", f"What is meant here? “{big}.”", term, [t for t, _ in others], f"{term}: {meaning}.", rng, [f"{t}: {m}." for t, m in others])
        return _mcq("medium", f"What does “{term}” mean?", big, [m[0].upper() + m[1:] for _, m in others], f"This describes {term}.", rng, [f"This describes {t}." for t, _ in others])
    return make


def _program(level, code, why):
    def make(rng):
        output, trace = bank.run_program(code)
        return {"section": "output", "difficulty": level, "question": "What does this Python program print?", "language": "Python", "code": code, "answer": output,
                "explanation": why, "trace": trace, "verified": True}
    return make


def _tested(level, language, code, output, why):
    return lambda rng: {"section": "output", "difficulty": level, "question": f"What does this {language} program print?", "language": language,
                        "code": c_program(code) if language == "C" else code, "answer": output, "explanation": why, "trace": [], "verified": True}


@lru_cache(maxsize=1)
def _makers():
    """{letter of the subject: [functions that make one question each]}, in a mixed but fixed order."""
    found = {letter: [] for letter in SUBJECTS}
    letter = None
    for line in filter(None, pool_text.CHOICES.splitlines()):
        if line.startswith("## "):
            letter = line[3:]
        else:
            level, rest = line.split(" | ", 1)
            found[letter].append(_line(level, rest.replace("\\n", "\n")))
    for words, lines in bank_text.CHOICES:
        found["E" if words.startswith(ENGLISH) else "R"] += [_line("medium", line) for line in lines]
    for words, makers in read_templates():
        first = re.split(r"[ |]", words)[0]
        found[OTHER_NUMBERS.get(first, "N")] += [_number(maker) for maker in makers]
    groups = [g for _, g in bank_concepts.GROUPS]
    for name, letter in CONCEPTS:
        group = next(g for words, g in bank_concepts.GROUPS if re.search(words, name))
        found[letter] += [_line("medium", line) for line in group["?"]] + [_term(group["="], i, i % 2 == 0) for i in range(len(group["="]))]
    found["O"] += [_tested(*p) for p in pool_text.PROGRAMS]
    found["O"] += [_program(*p) for _, programs in bank_code.MORE_PROGRAMS for p in programs]
    for letter, makers in found.items():
        random.Random(letter).shuffle(makers)
    return found


def past_types(key):
    """The new questions of the types that were reported from earlier years (pipeline/past_types.py)."""
    made, company = [], None
    for line in filter(None, QUESTIONS.splitlines()):
        if line.startswith("## "):
            company = line[3:]
        elif company == key:
            level, letter, rest = line.split(" | ", 2)
            question, right, *wrong, why = rest.split(" | ")
            made.append(_mcq(level, question, right, wrong, why, random.Random(question)) | {"area": SUBJECTS[letter], "past": True, "uploaded": True})
    return made


def deal(number, mix, own):
    """number: place of the company in the list. mix: {letter: how many}. own: its questions so far, to avoid repeats."""
    made, texts, kinds = [], [full_text(q) for q in own], {pattern(q) for q in own}
    for letter, count in mix.items():
        makers = _makers()[letter]
        start, taken = number * count % len(makers), 0
        for step in range(len(makers)):
            if taken == count:
                break
            place = (start + step) % len(makers)
            q = makers[place](random.Random(f"{number}-{letter}-{place}"))
            text, kind = full_text(q), pattern(q)
            if kind in kinds or any(similarity(text, old) >= SAME for old in texts):
                continue
            kinds.add(kind)
            texts.append(text)
            made.append(q | {"area": SUBJECTS[letter], "uploaded": True})
            taken += 1
    return made
