"""Turns short lists of questions into the same form as uploaded questions. Used by the company sets."""
import random

from safe_math import safe_calculate

# One letter for each question of a list says its subject (AREAS in the company files).
SUBJECTS = {"N": "Numbers", "R": "Reasoning", "E": "English", "P": "Programming", "D": "Data structures", "Q": "Databases", "S": "Operating systems",
            "W": "Networks", "Y": "Physics", "C": "Circuits", "L": "Logic gates", "M": "Maths",
            "A": "Probability", "O": "Code output"}


def build(mcq, output, numbers, interview, areas=None):
    """mcq: (difficulty, question, right option, why, [(wrong option, why)] × 3)
    output: (difficulty, code, output, explanation, [(line, values, note)]) in C, or with "Python" as a sixth value
    numbers: (difficulty, question, formula, {symbol: meaning}, [steps], expression, unit)
    interview: (question, what a good answer contains, [(next question, answer)])
    areas: {"MCQ": "EERR…", "NUMBERS": …}, the subject letters"""
    made, areas = [], areas or {}
    of = lambda name, i, usual: SUBJECTS[areas[name][i]] if name in areas else usual
    for i, (level, question, right, why, wrong) in enumerate(mcq):
        options = [(right, why), *wrong]
        random.Random(question).shuffle(options)            # the same order every time
        made.append({"section": "mcq", "area": of("MCQ", i, "Programming"), "difficulty": level, "question": question, "options": [o for o, _ in options],
                     "correct_index": [o for o, _ in options].index(right), "option_reasons": [r for _, r in options]})
    for level, code, answer, why, trace, *other in output:
        language = other[0] if other else "C"
        made.append({"section": "output", "area": "Code output", "difficulty": level, "question": f"What does this {language} program print?", "language": language,
                     "code": code if other else c_program(code), "answer": answer, "explanation": why,
                     "trace": [{"line": a, "values": b, "note": c} for a, b, c in trace], "verified": True})
    for i, (level, question, formula, symbols, steps, expression, unit) in enumerate(numbers):
        made.append({"section": "quantitative", "area": of("NUMBERS", i, "Numbers"), "difficulty": level, "question": question, "formula": formula,
                     "symbols": [{"symbol": s, "meaning": m} for s, m in symbols.items()], "steps": steps, "expression": expression,
                     "final_value": round(safe_calculate(expression), 2), "unit": unit})
    for question, answer, more in interview:
        made.append({"section": "interview", "area": "Interview", "difficulty": "medium", "question": question, "answer": answer,
                     "follow_ups": [{"question": q, "answer": a} for q, a in more]})
    return [q | {"uploaded": True} for q in made]


def c_program(code):
    """Puts the lines into main(). Functions can stand first, with a line --- after them."""
    before, _, body = code.rpartition("\n---\n")
    return "#include <stdio.h>\n\n" + (before + "\n\n" if before else "") + "int main() {\n" + "\n".join("    " + line for line in body.split("\n")) + "\n    return 0;\n}"
