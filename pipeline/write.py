"""Step 4: write questions for ONE section. Invalid output is retried once."""
import random

from ai.errors import BadOutput
from ai.json_tools import wrap_web_data
from pipeline.research import facts_as_text
from pipeline.sections import SECTIONS, find_problem, question_schema


def write_questions(ai, topic, section, difficulty, count, sources, old_questions, examples=()):
    info = SECTIONS[section]
    level = "a mix of easy, medium and hard" if difficulty == "mixed" else f"all {difficulty}"
    prompt = (
        f"Topic: {topic!r}\nFacts found on the web:\n{facts_as_text(sources)}\n\n"
        f"Write {count} placement-style questions for the section '{info['name']}'. "
        f"Difficulty: {level}.\n{info['guide']}\n"
        "Base each question on the facts above, and set source_number to the source it uses. "
        "Each question must be complete on its own, so do not say 'according to the source'. "
        "Never say that a company or exam asked a question."
    )
    if examples:                       # the student's own uploads show the AI which style to copy
        prompt += "\nCopy the style and level of these examples, but ask new things:\n" + wrap_web_data(
            "\n".join(f"- {q['question'][:400]}" for q in random.sample(examples, min(5, len(examples)))))
    if old_questions:
        prompt += "\nDo not repeat these questions:\n" + "\n".join(f"- {q[:150]}" for q in old_questions[-30:])

    fix = ""
    for attempt in (1, 2):
        problems = []
        good = []
        try:
            reply = ai.ask_json(prompt + fix, question_schema(section), f"Write {info['name']}")
            for q in reply["questions"]:
                problem = find_problem(section, q, len(sources))
                problems.append(problem) if problem else good.append(q)
            if not reply["questions"]:
                problems.append("the list of questions is empty")
        except BadOutput as error:
            problems.append(str(error))

        # On the second try, keep whatever is valid.
        if not problems or (attempt == 2 and good):
            break
        fix = "\n\nYour last reply had mistakes. Fix them: " + "; ".join(problems[:5])
    if not good:
        raise BadOutput(f"The AI's questions were not valid: {problems[0]}")

    if section == "mcq":
        for q in good:
            _shuffle_options(q)
    return good[:count]


def _shuffle_options(q):
    """AIs often put the right answer in the same place, so mix the options ourselves."""
    order = random.sample(range(4), 4)
    q["options"] = [q["options"][i] for i in order]
    q["option_reasons"] = [q["option_reasons"][i] for i in order]
    q["correct_index"] = order.index(q["correct_index"])
