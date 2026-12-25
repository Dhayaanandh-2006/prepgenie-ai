"""Compares an answer with the correct one. Used for the student AND for the AI's second answer."""
import re

from pipeline.sections import LETTERS, SECTIONS, right_answer
from safe_math import close_enough, safe_calculate


def is_correct(section, data, given):
    """True / False, or None when only a person (or a second AI) can judge it."""
    kind = SECTIONS[section]["kind"]
    given = str(given).strip()
    expected = right_answer(section, data)

    if kind == "open":
        return None
    if kind == "choice":
        return _option_number(section, given) == expected
    if kind == "number":
        value = _read_number(given)
        return value is not None and close_enough(value, expected)
    if kind == "code":
        return _same_output(given, expected)
    return _plain(given) in {_plain(a) for a in [expected, *data.get("accepted", [])]}


def _option_number(section, given):
    """Accepts '2', 'C' or 'C) text'. For True/False it also accepts the words."""
    if section == "truefalse":
        return {"true": 0, "false": 1, "0": 0, "1": 1}.get(given.lower().rstrip("."))
    if given.isdigit():
        return int(given)
    match = re.match(r"\(?([A-Da-d])(?![A-Za-z])", given)
    return LETTERS.index(match.group(1).upper()) if match else None


def _read_number(given):
    """Read '2.5', '1,200', '5/2' or '2.5 A'."""
    given = given.replace(",", "").replace("−", "-")
    try:
        return safe_calculate(given)
    except ValueError:
        match = re.match(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", given)
        return float(match.group()) if match else None


def _same_output(a, b):
    """Program output must match exactly, except for spaces at line ends."""
    def clean(text):
        return [line.rstrip() for line in text.strip().splitlines()]
    return clean(a) == clean(b)


def _plain(text):
    """'Direct-Current ' and 'direct current' count as the same answer."""
    text = re.sub(r"[-_\s]+", " ", str(text).lower())
    return re.sub(r"^(the|a|an) ", "", text.strip(" .'\""))
