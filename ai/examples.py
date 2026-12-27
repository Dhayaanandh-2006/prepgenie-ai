"""Finds solved questions of the company sets that are like the student's question. The chat teaches with the same method
and makes new questions of the same type. This is a search in our own files, not a trained AI."""
import math
import random
import re
from collections import Counter
from functools import lru_cache

from pipeline.companies import COMPANIES, company_questions

COMMON = set("a an the is are was of in on at to and or for with from by it its this that what how which who why me my i you we can do does did give ask tell show "
             "explain question questions answer solve find please one some another more type types same like about using use each has have be if then "
             "hi hello hey thanks thank ok yes no difference between example simple write program print code am not".split())
ENOUGH = 0.35                           # how much of the student's words a question must share
NOTE = ("SOLVED EXAMPLES from this website. Their answers are checked. Use the same method and the same style: formula with every letter explained, then the steps, then the answer.\n"
        "If the student wants practice questions, make a new one of these types with other numbers, chosen so that the result is a simple number. Write ONLY the question and the words 'Send me your answer.' "
        "Do not write the answer, the formula or the steps before the student has answered. Then write the steps first, and only after them say if the student is right. Then ask the next one.\n"
        "Call it a practice question. Never say that they are real questions of a company. Do not talk about these examples if they do not fit.")


def _words(text):
    return {w.removesuffix("s") for w in re.findall(r"[a-zµμωθπρ]{2,}", text.lower()) if w not in COMMON}


@lru_cache(maxsize=1)
def _library():
    """([(company, text of the solved question, its words)], how rare each word is)"""
    library = []
    for key in COMPANIES:
        for q in company_questions(key):
            if q["section"] == "quantitative":
                symbols = ", ".join(f"{s['symbol']} = {s['meaning']}" for s in q["symbols"])
                text = f"Question: {q['question']}\nFormula: {q['formula']} ({symbols})\nSteps: {'; '.join(q['steps'])}\nAnswer: {q['final_value']:g} {q['unit']}".strip()
            elif q["section"] == "mcq":
                right = q["correct_index"]
                text = f"Question: {q['question']}\nAnswer: {q['options'][right]}. {q['option_reasons'][right]}"
            elif q["section"] == "output":
                text = f"Question: {q['question']}\n{q['code']}\nAnswer: {q['answer']}. {q['explanation']}"
            else:
                text = f"Interview question: {q['question']}\nA good answer: {q['answer']}"
            library.append((key, text, _words(text)))
    count = Counter(word for _, _, words in library for word in words)
    return library, {word: math.log(len(library) / n) + 0.1 for word, n in count.items()}


def solved_examples(messages, most=4):
    """Text for the AI, or "" if no saved question fits. A follow-up like "another one" also looks at the message before."""
    asked = [m["content"][:600] for m in messages if m["role"] == "user"][-2:]
    library, rare = _library()
    words = _words(" ".join(asked))
    company = next((key for text in reversed(asked) for key in COMPANIES if re.search(rf"\b{key}\b", text.lower())), None)
    if company:
        library, words = [entry for entry in library if entry[0] == company], words - {company}
    known = {w for w in words if w in rare}
    total = sum(rare.get(w, 4) for w in words)           # 4: a word that no saved question has
    def score(entry):                                    # one shared word is only enough if the student wrote no other word
        shared = known & entry[2]
        return sum(rare[w] for w in shared) / total if len(shared) > 1 or len(shared) == len(words) > 0 else 0
    scored = [(score(entry), entry[1]) for entry in library]
    best = [text for points, text in sorted(scored, key=lambda s: -s[0]) if points >= ENOUGH][:most]
    if company and len(best) < most:                    # "ask me Soliton questions" names no topic, so some are chosen at random
        best += random.sample([text for _, text in scored if text not in best], most - len(best))
    return NOTE + "\n\n" + "\n\n".join(best) if best else ""
