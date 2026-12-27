"""Step 6: remove questions that are almost the same as another one."""
import re
from functools import lru_cache

SAME = 0.8   # 80% of the words are shared


def full_text(q):
    """The question plus the parts that make it different from others."""
    return " ".join(str(q.get(name, "")) for name in ("question", "code", "assertion", "reason"))


def pattern(q):
    """The question without its numbers. Two questions with the same pattern are the same kind of problem."""
    text = re.sub(r"^Answer and explain why\.|^Which formula gives the answer directly\?|^Which formula solves this kind of problem\? Explain each symbol\.", "", full_text(q))
    # Three ways to ask an interviewer's "What is X?"
    text = re.sub(r"^(?:An interviewer asks: “What (?:is|are)|How would you explain|You wrote “)\s*(?:(?:an?|the) )?(.+?)"
                  r"(?:\?” How would you answer\?| to a friend who has never heard of it\?|” on your resume\..*)$", r"interview about \1", text.strip())
    rule = ""
    if re.search(r"(?:next|missing) number:", text):        # a series looks the same until you know its rule
        rule = q.get("formula") or q["option_reasons"][q["correct_index"]].split("\n")[0]
    if re.search(r"\bcoded?\b", text):                      # "If CAT is coded as DBU"
        text = re.sub(r"\b[A-Z]{2,}\b", "#", text)
    text = re.sub(r"\b(?:north|south|east|west|left|right)\b", "#", text.lower())
    text = re.sub(r"\d+(?:[.,]\d+)*", "#", f"{text} {rule.lower()}")
    return " ".join(re.sub(r"#(?:,\s*#)+", "#", text).split())


def one_per_pattern(questions, group=lambda q: None, pattern_of=lambda q: q):
    """Keep the first question of each pattern (inside each group, if there are groups)."""
    seen, kept = set(), []
    for q in questions:
        mark = (group(q), pattern(pattern_of(q)))
        if mark not in seen:
            seen.add(mark)
            kept.append(q)
    return kept


@lru_cache(maxsize=20_000)            # the same texts are compared many times
def word_set(text):
    return frozenset(re.findall(r"\w+|[^\w\s]", text.lower()))


def similarity(a, b):
    """Jaccard similarity: shared words / all words. 1.0 means the same words."""
    a, b = word_set(a), word_set(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def remove_duplicates(new_questions, old_texts):
    kept, texts = [], list(old_texts)
    for q in new_questions:
        text = full_text(q)
        if all(similarity(text, other) < SAME for other in texts):
            kept.append(q)
            texts.append(text)
    return kept
