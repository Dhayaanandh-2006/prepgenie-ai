"""The study plan: from today to the day of the drive, a few tasks for each day.

The order is: programming language, data structures, databases + systems + networks. Aptitude runs through all days.
The last part belongs to the company, tests and interviews. The same answers always give the same plan.
"""
from datetime import date, timedelta
from urllib.parse import quote

# The most useful topics are first, because a short plan only reaches these.
LANGUAGES = {
    "c": ("C", ["Pointers in C", "C Structures", "Dynamic Memory Allocation in C"]),
    "cpp": ("C++", ["C++ Standard Template Library", "C++ Virtual Functions", "C++ Templates"]),
    "java": ("Java", ["Java Strings", "Java Collections", "Java Inheritance", "Java Interfaces", "Java Exception Handling", "Java Multithreading"]),
    "python": ("Python", ["Python Lists", "Python Dictionaries", "Python Functions", "Python Exceptions", "Python Generators", "Python Decorators"]),
}
DSA = ["Arrays", "Time Complexity", "Sorting Algorithms", "Binary Search", "Recursion", "Linked List", "Stack Data Structure", "Queue Data Structure", "Hash Table",
       "Binary Search Tree", "Heap Data Structure", "Breadth First Search", "Depth First Search", "Dynamic Programming", "Greedy Algorithm", "Backtracking", "Graph Data Structure", "Trie"]
CORE = ["SQL Joins", "SQL Group By", "Database Normalization", "Encapsulation", "Inheritance", "Polymorphism", "Process Scheduling", "Deadlock", "OSI Model", "TCP and UDP",
        "Relational Keys", "ACID Transactions", "Paging", "Virtual Memory", "HTTP and HTTPS", "DNS", "Database Index", "Semaphores", "Threads and Processes", "IP Addressing", "Subnetting", "Abstraction", "SOLID Principles"]
APTITUDE = ["Percentage", "Number Series", "Time and Work", "Subject Verb Agreement", "Profit and Loss", "Coding and Decoding", "Time Speed and Distance", "Synonyms", "Ratio and Proportion", "Blood Relations",
            "Averages", "English Tenses", "HCF and LCM", "Seating Arrangement", "Probability", "Antonyms", "Simple Interest", "Direction Sense", "Problems on Trains", "English Prepositions", "Number System", "Syllogism",
            "Permutations and Combinations", "Reading Comprehension", "Compound Interest", "Clocks", "Problems on Ages", "Active and Passive Voice", "Boats and Streams", "Calendars", "Pipes and Cisterns", "Data Tables",
            "Mixture and Alligation", "Logical Puzzles", "Partnership", "Analogy", "Mensuration", "Direct and Indirect Speech", "Pie Charts", "Data Sufficiency"]
MOST_DAYS = 365


def make_plan(start, drive, language, hours, company=None):
    """start, drive: dates. hours: 1 to 4 a day. company: (key, name) or None. Returns [{"date", "part", "tasks"}]."""
    total = max(1, min((drive - start).days, MOST_DAYS))             # the last study day is the day before the drive
    ending = min(max(1, round(total * .2)), 14) if total > 2 else 0   # days for the company, tests and interviews
    study = total - ending
    each = 1 if hours == 1 else 2 if hours < 4 else 3                # new topics a day
    name, language_topics = LANGUAGES[language]
    main = _fit([(f"{name} basics", language_topics), ("Data structures and algorithms", DSA), ("Databases, systems and networks", CORE)], study * each - study // 7 * each)

    days, at = [], 0
    for n in range(total):
        day = start + timedelta(days=n)
        tasks = [_task("daily", day.isoformat(), "Answer the 10 daily questions", "/daily")]
        if n >= study:
            part = "Company and interviews"
            tasks += _last_part(n - study, total - n, day, company)
        elif n % 7 == 6:
            part = "Test day"
            tasks += [_task("test", day.isoformat(), "Take a mock test and read the report", "/mock"), _task("weak", day.isoformat(), "Repeat your two weakest topics", "/weak-topics")]
        else:
            part = "Repeat"
            for _ in range(each):
                again = at >= len(main)
                part_name, topic = main[at % len(main)]
                part = part_name if part == "Repeat" and not again else part
                tasks.append(_topic(topic, f"repeat {at // len(main)}" if again else "", "Repeat" if again else "Learn and practice"))
                at += 1
            practice = APTITUDE[(n - n // 7) % len(APTITUDE)]
            tasks.append(_topic(practice, "" if n - n // 7 < len(APTITUDE) else f"repeat {(n - n // 7) // len(APTITUDE)}", "Aptitude"))
            if hours > 1 and n % 2:
                tasks.append(_task("code", day.isoformat(), f"Solve one coding problem in {name}", "/code"))
        days.append({"date": day.isoformat(), "part": part, "tasks": tasks})
    return days


def _fit(parts, places):
    """All topics if there is room for them. Else the first ones of each part, each part with its share."""
    places = max(places, len(parts))
    everything = sum(len(topics) for _, topics in parts)
    share = min(1, places / everything)
    kept = [(name, topic) for name, topics in parts for topic in topics[:max(1, int(len(topics) * share))]]
    return kept[:places] if share < 1 else kept


def _last_part(n, left, day, company):
    key = day.isoformat()
    if left == 1:
        return [_task("rest", key, "Read your formulas and wrong answers once more, pack your papers and sleep early", "/progress")]
    where = (f"/companies/{company[0]}", f"/mock?company={company[0]}", company[1]) if company else ("/companies", "/mock", "the company")
    choices = [
        [_task("company", key, f"Read the rounds of {where[2]} and practice 25 questions of its set", where[0]), _task("interview", key, "Do one mock interview about yourself", "/interview")],
        [_task("exam", key, f"Take a test in the style of {where[2]}", where[1]), _task("wrong", key, "Do your wrong questions again", "/progress")],
        [_task("code", key, "Solve two coding problems with the clock", "/code"), _task("interview", key, "Do one technical mock interview", "/interview")],
    ]
    return choices[n % 3]


def _topic(name, extra, word):
    return _task("topic", f"{name} {extra}".strip(), f"{word}: {name}", "/?topic=" + quote(name))


def _task(kind, name, text, link):
    return {"key": f"{kind}:{name}", "text": text, "link": link}


def read_date(text):
    try:
        return date.fromisoformat(str(text))
    except ValueError:
        return None
