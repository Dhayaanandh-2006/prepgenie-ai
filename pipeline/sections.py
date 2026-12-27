"""The 10 question sections: what to ask the AI for, and the rules for a good question.

Each section has:
  fields - extra JSON fields the AI must return
  public - which of those fields may be shown BEFORE the student clicks "View Answer"
  kind   - how two answers are compared: choice, number, text, code or open
  guide  - instructions for the AI
"""
import json
import re

from ai.json_tools import BOOLEAN, INTEGER, NUMBER, TEXT, list_of, obj, one_of
from safe_math import close_enough, safe_calculate

LETTERS = "ABCD"
ASSERTION_OPTIONS = [
    "Both are true, and the reason correctly explains the assertion",
    "Both are true, but the reason does not explain the assertion",
    "The assertion is true, but the reason is false",
    "The assertion is false, but the reason is true",
]

SECTIONS = {
    "mcq": {
        "name": "MCQ", "kind": "choice", "public": ["options"],
        "fields": {"options": list_of(TEXT), "correct_index": INTEGER,
                   "option_reasons": list_of(TEXT)},
        "guide": "Give exactly 4 different options and only one correct option. correct_index is "
                 "0 to 3. option_reasons has 4 items in the same order: why that option is right "
                 "or wrong. Do not write option letters inside the reasons.",
    },
    "quantitative": {
        "name": "Quantitative", "kind": "number", "public": ["unit"],
        "fields": {"formula": TEXT, "symbols": list_of(obj(symbol=TEXT, meaning=TEXT)),
                   "steps": list_of(TEXT), "expression": TEXT, "final_value": NUMBER, "unit": TEXT},
        "guide": "Numerical problems with one number as the answer. expression is the full "
                 "calculation using numbers only, like '12 / (4 + 2)' or 'sqrt(9) * 2'. Allowed: "
                 "+ - * / ** ( ) sqrt sin cos tan log log10 log2 exp radians factorial comb perm "
                 "pi. Trig functions use radians. The expression must give final_value in the given unit. Use "
                 "an empty unit if there is none. Explain every symbol, including its unit.",
    },
    "theory": {
        "name": "Short Theory", "kind": "open", "public": [],
        "fields": {"answer": TEXT},
        "guide": "Conceptual questions. The answer is 2 to 3 lines.",
    },
    "long": {
        "name": "Long Answer", "kind": "open", "public": [],
        "fields": {"parts": list_of(obj(heading=TEXT, text=TEXT)), "example": TEXT},
        "guide": "Questions that need a detailed answer. parts has 3 to 5 headed parts. example is "
                 "one worked or real-life example.",
    },
    "interview": {
        "name": "Placement / Interview", "kind": "open", "public": [],
        "fields": {"answer": TEXT, "follow_ups": list_of(obj(question=TEXT, answer=TEXT))},
        "guide": "Questions an interviewer may ask about this topic. answer is what a good student "
                 "would say aloud. Give 2 or 3 likely follow_ups with short answers.",
    },
    "output": {
        "name": "Code Output", "kind": "code", "public": ["language", "code"],
        "fields": {"language": TEXT, "code": TEXT, "answer": TEXT, "explanation": TEXT,
                   "trace": list_of(obj(line=TEXT, values=TEXT, note=TEXT))},
        "guide": "Ask the student to predict the output of a short program (at most 15 lines, "
                 "Python unless the topic needs another language). No random numbers, time, input, "
                 "files or memory addresses. answer is the exact printed output. trace is a table: "
                 "the line that runs, the variable values after it, and a note.",
    },
    "coding": {
        "name": "Coding Problems", "kind": "open", "public": ["examples"],
        "fields": {"examples": list_of(obj(input=TEXT, output=TEXT)), "hints": list_of(TEXT),
                   "language": TEXT, "solution": TEXT, "explanation": TEXT,
                   "time_complexity": TEXT, "space_complexity": TEXT},
        "guide": "Placement-style coding problems with clear input and output. Give 1 or 2 "
                 "examples, 2 or 3 hints from small to big, a commented solution (Python unless "
                 "the topic needs another language) and the time complexity with a reason.",
    },
    "blanks": {
        "name": "Fill in the Blanks", "kind": "text", "public": [],
        "fields": {"answer": TEXT, "accepted": list_of(TEXT), "explanation": TEXT},
        "guide": "One sentence with exactly one blank written as ____. Only one answer should be "
                 "possible. accepted lists other correct spellings or names, or is empty.",
    },
    "truefalse": {
        "name": "True or False", "kind": "choice", "public": [],
        "fields": {"correct": BOOLEAN, "explanation": TEXT},
        "guide": "A statement that is clearly true or clearly false. Mix both. explanation gives "
                 "the reason, and the corrected statement if it is false.",
    },
    "assertion": {
        "name": "Assertion & Reason", "kind": "choice", "public": ["assertion", "reason"],
        "fields": {"assertion": TEXT, "reason": TEXT, "correct_index": INTEGER,
                   "explanation": TEXT},
        "guide": "question is 'Choose the correct option for this assertion and reason.' "
                 "correct_index: " + "; ".join(f"{i} = {t}" for i, t in enumerate(ASSERTION_OPTIONS)),
    },
}
DIFFICULTIES = ("easy", "medium", "hard")

# We cannot prove such claims, so questions that contain one are thrown away.
COMPANY_CLAIM = re.compile(
    r"\basked (?:in|by|at|during) [A-Z]"
    r"|\b(?:TCS|Infosys|Wipro|Accenture|Cognizant|Capgemini|Deloitte|IBM|Zoho|HCL|Amazon|Google"
    r"|Microsoft|Meta|Flipkart)\b.{0,40}\b(?:interview|asked|placement|exam|test)"
)


def question_schema(section):
    """The JSON shape for a list of questions in this section."""
    return obj(questions=list_of(obj(
        question=TEXT, difficulty=one_of(*DIFFICULTIES), source_number=INTEGER,
        **SECTIONS[section]["fields"],
    )))


def find_problem(section, q, source_count):
    """Rules that a JSON schema cannot check. Returns a message, or None if all is fine."""
    if not q["question"].strip():
        return "question is empty"
    if not 1 <= q["source_number"] <= source_count:
        return f"source_number must be 1 to {source_count}"
    if COMPANY_CLAIM.search(json.dumps(q, ensure_ascii=False)):
        return "do not claim that a company asked a question"

    if section == "mcq":
        if len({o.strip().lower() for o in q["options"]}) != 4 or len(q["options"]) != 4:
            return "options must have 4 different items"
        if len(q["option_reasons"]) != 4:
            return "option_reasons must have 4 items"
    if section in ("mcq", "assertion") and not 0 <= q["correct_index"] <= 3:
        return "correct_index must be 0 to 3"
    if section == "quantitative":
        if not q["steps"] or not q["symbols"] or not q["formula"].strip():
            return "formula, symbols and steps are required"
        try:
            value = safe_calculate(q["expression"])      # our own calculator, not the AI
        except ValueError as error:
            return f"expression {q['expression']!r}: {error}"
        if not close_enough(value, q["final_value"]):
            return f"expression gives {value:g}, but final_value is {q['final_value']:g}"
    if section == "blanks" and q["question"].count("____") != 1:
        return "question must have exactly one ____"
    if section == "long" and not q["parts"]:
        return "parts is empty"
    if section == "output" and (not q["code"].strip() or not q["trace"]):
        return "code and trace are required"
    if section == "coding" and (not q["solution"].strip() or not q["hints"]):
        return "solution and hints are required"
    return None


def public_data(section, data):
    """Only the parts that are safe to show before 'View Answer'."""
    shown = {name: data[name] for name in SECTIONS[section]["public"]}
    if section == "truefalse":
        shown["options"] = ["True", "False"]
    if section == "assertion":
        shown["options"] = ASSERTION_OPTIONS
    return shown


def right_answer(section, data):
    """The correct answer in its simplest form: an option number, a number or a text."""
    if section == "truefalse":
        return 0 if data["correct"] else 1
    if section in ("mcq", "assertion"):
        return data["correct_index"]
    if section == "quantitative":
        return data["final_value"]
    if section == "long":
        return "\n".join(f"{p['heading']}: {p['text']}" for p in data["parts"])
    if section == "coding":
        return f"{data['solution']}\nTime complexity: {data['time_complexity']}"
    return data["answer"]

# On the home page: (easy name, what it means, part of the usual mix)
EASY_NAMES = {
    "mcq": ("Choose the answer", "Four options, one is right", True),
    "quantitative": ("Number problems", "Work out the answer", True),
    "theory": ("Short answers", "Explain it in 2 or 3 lines", True),
    "long": ("Long answers", "Explain it in full, with an example", False),
    "interview": ("Interview questions", "What an interviewer may ask you", True),
    "output": ("Read the code", "What does this program print?", False),
    "coding": ("Write code", "Solve a small programming problem", False),
    "blanks": ("Fill in the blank", "Find the missing word", False),
    "truefalse": ("True or false", "Is the sentence correct?", True),
    "assertion": ("Two statements", "Are both true, and does one explain the other?", False),
}
