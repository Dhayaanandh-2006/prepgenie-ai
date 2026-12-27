"""Exam-style tests: parts with their own time, and a report at the end."""

# A free pattern for everybody. The companies have their own patterns in pipeline/companies.py ("exam").
# part: (name, subjects that belong to it, number of questions, minutes)
GENERAL_EXAM = [
    ("Numbers", ["Numbers"], 10, 12),
    ("Reasoning", ["Reasoning"], 10, 10),
    ("English", ["English"], 10, 8),
    ("Programming", ["Programming", "Data structures", "Databases", "Operating systems", "Networks", "Code output"], 10, 10),
]
GRADED = ("mcq", "quantitative", "output", "truefalse", "blanks", "assertion")       # the server can mark these


def subject(row, data):
    """The subject of a question: its own label in a company set, or else the name of its topic."""
    return data.get("area") or row["topic"]


def pick_parts(rows, exam, choose):
    """Fills each part with questions of its subjects. choose(rows, count) picks from the rows that fit.
    rows: dicts with "id" and "area". Returns [{"name", "minutes", "questions"}]; a part without questions is left out."""
    parts, used = [], set()
    for name, subjects, count, minutes in exam:
        fits = [r for r in rows if r["area"] in subjects and r["id"] not in used]
        picked = choose(fits, count)
        used.update(r["id"] for r in picked)
        if picked:                                              # fewer questions get less time
            parts.append({"name": name, "minutes": max(1, round(minutes * len(picked) / count)), "questions": picked})
    return parts


def report(results, times, minutes):
    """results: [{"area", "was_correct", "given", "id", ...}]. times: {"question id": seconds}."""
    areas = {}
    for r in results:
        a = areas.setdefault(r["area"], {"name": r["area"], "questions": 0, "right": 0, "wrong": 0, "skipped": 0, "written": 0, "seconds": 0})
        a["questions"] += 1
        a["seconds"] += times.get(str(r["id"]), 0)
        a["skipped" if not r["given"] else "written" if r["was_correct"] is None else "right" if r["was_correct"] else "wrong"] += 1
    right = sum(a["right"] for a in areas.values())
    graded = len(results) - sum(a["written"] for a in areas.values())
    pace = minutes * 60 / len(results) if results else 0        # the time that one question may take
    for a in areas.values():
        possible = a["questions"] - a["written"]
        a["score"] = a["right"] / possible if possible else None
    weakest = sorted((a for a in areas.values() if a["score"] is not None and a["score"] < .7), key=lambda a: a["score"])
    return {"right": right, "graded": graded, "wrong": sum(a["wrong"] for a in areas.values()), "skipped": sum(a["skipped"] for a in areas.values()),
            "written": sum(a["written"] for a in areas.values()), "score": right / graded if graded else None, "seconds": sum(times.values()), "pace": round(pace),
            "areas": list(areas.values()), "next": [_advice(a, pace) for a in weakest[:3]]}


def _advice(a, pace):
    """One sentence that says what to do about a weak subject."""
    if a["skipped"] > a["wrong"]:
        text = "You left many of these empty. Practice with the clock, and answer the easy ones first."
    elif a["seconds"] / a["questions"] < pace * .4:
        text = "You answered these fast, but often wrong. Read each question twice and write down the steps."
    elif a["seconds"] / a["questions"] > pace * 1.3:
        text = "These took you long. Learn the short ways and the formulas first, then practice again."
    else:
        text = "Read the solutions of the wrong ones, then try 10 more questions of this subject."
    return {"name": a["name"], "score": a["score"], "text": text}
