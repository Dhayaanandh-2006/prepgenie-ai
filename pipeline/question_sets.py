"""Turns short lists of questions into the same form as uploaded questions. Used by the company sets."""
import random

from safe_math import safe_calculate


def build(mcq, output, numbers, interview):
    """mcq: (difficulty, question, right option, why, [(wrong option, why)] × 3)
    output: (difficulty, code, output, explanation, [(line, values, note)]) in C, or with "Python" as a sixth value
    numbers: (difficulty, question, formula, {symbol: meaning}, [steps], expression, unit)
    interview: (question, what a good answer contains, [(next question, answer)])"""
    made = []
    for level, question, right, why, wrong in mcq:
        options = [(right, why), *wrong]
        random.Random(question).shuffle(options)            # the same order every time
        made.append({"section": "mcq", "difficulty": level, "question": question, "options": [o for o, _ in options],
                     "correct_index": [o for o, _ in options].index(right), "option_reasons": [r for _, r in options]})
    for level, code, answer, why, trace, *other in output:
        language = other[0] if other else "C"
        made.append({"section": "output", "difficulty": level, "question": f"What does this {language} program print?", "language": language,
                     "code": code if other else c_program(code), "answer": answer, "explanation": why,
                     "trace": [{"line": a, "values": b, "note": c} for a, b, c in trace], "verified": True})
    for level, question, formula, symbols, steps, expression, unit in numbers:
        made.append({"section": "quantitative", "difficulty": level, "question": question, "formula": formula,
                     "symbols": [{"symbol": s, "meaning": m} for s, m in symbols.items()], "steps": steps, "expression": expression,
                     "final_value": round(safe_calculate(expression), 2), "unit": unit})
    for question, answer, more in interview:
        made.append({"section": "interview", "difficulty": "medium", "question": question, "answer": answer,
                     "follow_ups": [{"question": q, "answer": a} for q, a in more]})
    return [q | {"uploaded": True} for q in made]


def c_program(code):
    """Puts the lines into main(). Functions can stand first, with a line --- after them."""
    before, _, body = code.rpartition("\n---\n")
    return "#include <stdio.h>\n\n" + (before + "\n\n" if before else "") + "int main() {\n" + "\n".join("    " + line for line in body.split("\n")) + "\n    return 0;\n}"
