"""Reads questions that the student uploads: plain text, CSV or JSON.

Plain text:                              CSV: a first row with these names
    Q1. Which loop runs at least once?       question,a,b,c,d,answer,explanation,difficulty
    A) for
    B) while
    C) do while
    D) none
    Answer: C
    Explanation: It checks at the end.
"""
import csv
import io
import json
import re

MAX_QUESTIONS = 300
MARKER = re.compile(r"^(?:Q(?:uestion)?\s*\.?\s*\d+\s*[.):\-]?|Q(?:uestion)?\s*[.):])\s*(.*)$", re.I)
NUMBER = re.compile(r"^\d{1,3}\s*[.)]\s+(.*)$")
OPTION = re.compile(r"^\(?([A-Da-d])\s*[).:]\s*(.+)$")
FIELD = re.compile(r"^(?:the\s+)?(?:correct\s+)?(answer|ans|explanation|reason|solution|difficulty|level)\s*[:=\-]\s*(.*)$", re.I)
FIELD_NAMES = {"ans": "answer", "reason": "explanation", "solution": "explanation", "level": "difficulty"}
# Words that come along when a page of this website is copied.
NOISE = {"mcq", "quantitative", "short theory", "easy", "medium", "hard", "view answer", "☆ bookmark", "★ bookmarked", "report wrong answer"}


def read_upload(text):
    """Returns (questions, problems). Each question: {"section", "question", "difficulty", ...section fields}."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").strip()
    questions, problems = [], []
    for number, raw in enumerate(_read(text), 1):
        if len(questions) == MAX_QUESTIONS:
            problems.append(f"Only the first {MAX_QUESTIONS} questions were read.")
            break
        try:
            questions.append(_build(raw))
        except ValueError as error:
            problems.append(f"Question {number} (“{raw.get('question', '')[:50]}”): {error}")
    return questions, problems


def _read(text):
    if text.startswith(("[", "{")):
        try:
            data = json.loads(text)
        except ValueError:
            data = None
        if isinstance(data, dict):
            data = data.get("questions")
        if isinstance(data, list):
            return [_row(item) for item in data if isinstance(item, dict)]
    first = text.split("\n", 1)[0].lower()
    if "question" in first and "answer" in first and re.search(r"[,;\t]", first):
        mark = max(",;\t", key=first.count)
        return [_row(row) for row in csv.DictReader(io.StringIO(text), delimiter=mark, skipinitialspace=True)]
    return _read_plain(text)


def _row(item):
    """One CSV or JSON row. Options may be a, option_a, "Option A" or a list."""
    item = {re.sub(r"[^a-z]", "", str(k).lower()): v for k, v in item.items() if k}
    options = item.get("options")
    if not isinstance(options, list):
        options = [item.get("option" + letter) or item.get(letter) for letter in "abcd"]
    clean = {FIELD_NAMES.get(k, k): str(v).strip() for k, v in item.items() if v is not None and not isinstance(v, (list, dict))}
    return clean | {"options": [str(o).strip() for o in options if o not in (None, "")]}


def _read_plain(text):
    found, now, last = [], None, "question"
    gap = False                                    # was the line before this one empty?
    for line in text.split("\n"):
        plain = line.strip()
        if not plain:
            gap = True
            continue
        if plain.lower() in NOISE:
            continue
        marker, number, field = MARKER.match(plain), NUMBER.match(plain), FIELD.match(plain)
        done = now is not None and "answer" in now
        # "2." may also be a list inside a question, so it starts a new one only after an answer.
        if now is None or marker or (done and not field and (number or gap)):
            now, last = {"question": "", "options": []}, "question"
            found.append(now)
            start = marker or number
            if start:
                line = plain = start[1]
        option = OPTION.match(plain)
        if field:
            last = FIELD_NAMES.get(field[1].lower(), field[1].lower())
            now[last] = field[2].strip()
        elif option and now["question"] and not done and len(now["options"]) == ord(option[1].upper()) - 65:
            now["options"].append(option[2].strip())
        elif plain:
            joint = "\n\n" if gap and now.get(last) else "\n"
            now[last] = (now.get(last, "") + joint + line.rstrip()).strip("\n")
        gap = False
    return [q for q in found if q["question"] or q["options"]]


def _build(raw):
    """Choose the question type from the shape of the answer."""
    question, answer = raw.get("question", "").strip(), raw.get("answer", "").strip()
    why, options = raw.get("explanation", "").strip(), raw["options"]
    if not question:
        raise ValueError("the question text is missing.")
    if not answer:
        raise ValueError("there is no line that starts with “Answer:”.")
    if len(question) > 3000 or len(answer) > 5000:
        raise ValueError("it is too long.")
    level = raw.get("difficulty", "").lower()
    q = {"question": question, "difficulty": level if level in ("easy", "medium", "hard") else "medium", "uploaded": True}
    if options:
        if len(options) != 4 or len({o.lower() for o in options}) != 4:
            raise ValueError("an MCQ needs exactly 4 different options.")
        right = _which(answer, options)
        reasons = [(why or "Your file marks this as the right answer.") if i == right else f"Your file gives {options[right]} as the answer." for i in range(4)]
        return q | {"section": "mcq", "options": options, "correct_index": right, "option_reasons": reasons}
    if answer.lower().rstrip(".") in ("true", "false"):
        return q | {"section": "truefalse", "correct": answer.lower().startswith("t"), "explanation": why or "This answer comes from your file."}
    if re.search(r"_{3,}", question):
        return q | {"section": "blanks", "question": re.sub(r"_{3,}", "____", question), "answer": answer, "accepted": [], "explanation": why}
    number = re.fullmatch(r"(₹|\$)?\s*(-?\d[\d,]*(?:\.\d+)?)\s*([^\d\s][^\d]{0,14})?", answer)
    if number:
        value = float(number[2].replace(",", ""))
        return q | {"section": "quantitative", "formula": "Worked answer from your file", "symbols": [], "steps": [why or f"Answer = {answer}"],
                    "expression": f"{value:.10g}", "final_value": value, "unit": (number[1] or number[3] or "").strip()}
    return q | {"section": "theory", "answer": "\n".join(filter(None, [answer, why]))}


def _which(answer, options):
    letter = re.match(r"^\(?([A-Da-d])(?:\s*[).:].*)?$", answer, re.S)
    same = [i for i, option in enumerate(options) if option.lower() == answer.lower()]
    if same:
        return same[0]
    if letter:
        return "abcd".index(letter[1].lower())
    raise ValueError(f"the answer “{answer[:40]}” is not A, B, C, D or one of the options.")
