"""Step 5: solve every question again WITHOUT the first answer, and compare.

If the two answers disagree, the question is thrown away.
"""
import json

from ai.json_tools import BOOLEAN, INTEGER, TEXT, ask_with_retry, list_of, obj
from pipeline.grading import is_correct
from pipeline.sections import LETTERS, SECTIONS, public_data, right_answer

SOLVE_SCHEMA = obj(answers=list_of(obj(number=INTEGER, answer=TEXT)))
JUDGE_SCHEMA = obj(results=list_of(obj(number=INTEGER, agree=BOOLEAN)))

HOW_TO_ANSWER = {
    "choice": "answer is only the letter of the correct option (for True/False, the word True or "
              "False). If no option or several options are correct, answer 'none'.",
    "number": "Solve step by step, then set answer to only the final number, in the unit shown.",
    "text": "answer is only the missing word or words.",
    "code": "Run the code in your head line by line. answer is only the exact printed output.",
    "open": "answer in 2 to 5 sentences. For a coding problem, describe the best method and give "
            "its time complexity.",
}


def check_questions(ai, section, questions):
    """Return only the questions where both answers agree."""
    info = SECTIONS[section]

    # 1. Second solution. question_for_solver() leaves the first answer out.
    prompt = ("Solve these questions carefully. " + HOW_TO_ANSWER[info["kind"]] + "\n\n"
              + "\n\n".join(question_for_solver(n, section, q) for n, q in enumerate(questions, 1)))
    reply = ask_with_retry(ai, prompt, SOLVE_SCHEMA, f"Check {info['name']}")
    second = {a["number"]: a["answer"] for a in reply["answers"]}

    # 2. Compare in Python when we can. Written answers need a judge.
    agreed, unsure = set(), []
    for number, q in enumerate(questions, 1):
        if number not in second:
            continue                       # not solved = not checked = thrown away
        result = is_correct(section, q, second[number])
        if result:
            agreed.add(number)
        elif info["kind"] in ("open", "text"):
            unsure.append(number)          # 'emf' and 'voltage' may still mean the same
    if unsure:
        agreed |= _judge(ai, section, questions, second, unsure)
    return [q for number, q in enumerate(questions, 1) if number in agreed]


def question_for_solver(number, section, q):
    text = f"Question {number}: {q['question']}"
    for name, value in public_data(section, q).items():
        if name == "options":
            value = "\n" + "\n".join(f"{LETTERS[i]}) {option}" for i, option in enumerate(value))
        elif not isinstance(value, str):
            value = json.dumps(value, ensure_ascii=False)
        text += f"\n{name}: {value}"
    return text


def _judge(ai, section, questions, second, numbers):
    pairs = "\n\n".join(
        f"Question {n}: {questions[n - 1]['question']}\n"
        f"Answer 1: {right_answer(section, questions[n - 1])}\nAnswer 2: {second[n]}"
        for n in numbers
    )
    prompt = (
        "Two people answered each question separately. Set agree to true only if the answers "
        "have the same meaning, do not contradict each other, and are correct. One may have "
        "more detail. For code, different correct methods are fine if Answer 1 solves the "
        "problem and states its own time complexity correctly.\n\n" + pairs
    )
    reply = ask_with_retry(ai, prompt, JUDGE_SCHEMA, f"Compare {SECTIONS[section]['name']}")
    return {r["number"] for r in reply["results"] if r["agree"] and r["number"] in numbers}
