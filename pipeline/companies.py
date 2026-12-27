"""The companies on the Companies page. To add one: write a question file like zoho.py and add an entry here."""
from functools import lru_cache

from pipeline import accenture, amazon, capgemini, cognizant, infosys, microsoft, soliton, tcs, wipro, zoho
from pipeline.pool import deal, past_types
from pipeline.question_sets import build

GFG, PREP, FACE = "https://www.geeksforgeeks.org/zoho-interview-experience-off-campus-2022/", "https://placementpreparation.io/zoho/recruitment-process", "https://faceprep.in/article/amazon-pattern-update/"

# mix: how many of the common questions this company gets, by the subject letters of question_sets.py
# exam: the timed test, (part, subjects, questions, minutes)
# rounds: (name, time or size, text)   leetcode: (number, title, address on leetcode.com, level)   sources: (title, address)
COMPANIES = {
    "soliton": {
        "name": "Soliton", "module": soliton, "mix": {"L": 16, "A": 18, "R": 20, "S": 16, "N": 22, "D": 8},
        "topic": "Soliton practice set",
        "exam": [("Physics and circuits", ["Physics", "Circuits", "Logic gates"], 10, 20), ("Maths", ["Maths", "Numbers", "Reasoning"], 5, 10), ("C and computer science", ["Programming", "Code output", "Data structures", "Databases", "Operating systems", "Networks"], 10, 15)],
        "note": "Made from the files you uploaded. It is not from the company, and the next drive can be different.",
        "subjects": "Physics, circuits, maths, C output, computer science and interview questions.",
        "rounds": [
            ("First test", "25 questions, plus 3 easy C programs in 1 hour", "Computer science students got computer science questions, and electronics students got electronics. Both parts counted together: 710 students, 393 passed."),
            ("Written test", "About 1 hour, 10 questions, no options", "Circuits, mechanics, C pointers and recursion, a heap, round robin, network delay, volume and area. The formulas are on the front page. Write your steps on the rough sheet, because a right method can get marks. 293 students took part, 38 passed."),
            ("Programming round", "1 hour, 3 programs in C", "Arrays and strings, often without library functions. One question after the other, and you cannot go back. Every test case gives marks. 28 passed."),
            ("Technical and HR interview", "On the same day", "Your resume, your projects, favourite subjects, and the questions that you could not solve before. 16 passed."),
            ("Long programming round", "3 to 4 hours, 3 programs in C", "First explain your idea to a mentor. You may only start to type when the mentor agrees. 12 passed."),
            ("System design", "Group talk, own design, presentation", "Examples: sensor data to a cloud database, or a bus stand. Draw blocks, name the limits, and answer questions that others could not answer."),
            ("Essay", "Short texts", "About yourself, why you want to join, what you and the company can give each other, and your next 5 years. 8 students were selected."),
        ],
        "tips": ["Solve one easy, one medium and one hard coding question each day in C. Use the clock.", "Say your idea aloud before you type. This is what the mentor round tests.",
                 "Practice without strlen, strcpy, strcmp and sort functions.", "Know every line of your resume. Do not write anything that you cannot explain."],
        "order": ["Total resistance, current through one resistor, find E and I", "Collisions and momentum", "Work by integration, power and motors", "Logic gates: waveforms, truth tables, Boolean expressions", "Where a line meets a circle or a parabola",
                  "Area and volume", "Round robin, AVL tree, BFS, heap and cache", "Probability, mean and variance", "Number series, coding and blood relations", "Op-amp", "Escape velocity, capacitor, multiplexer and DFA"],
        "leetcode": [], "sources": [],
        "challenges": ["special-number", "multiply-sort", "letters-then-sum", "compare-selected", "length-reverse", "string-search", "traffic-signal", "letters-only", "unique-words", "add-index", "letter-count",
                       "series-term", "matrix-multiply", "merge-sorted", "swap-rows", "temperature-safety", "binary-addition", "mug-filling", "reverse-bits", "word-encryption", "next-smaller", "no-neighbours",
                       "normalise", "number-format", "maze-paths", "palindrome-subsequence", "palindrome-build", "remove-part", "super-strings", "equal-frequency", "missing-number"],
    },
    "zoho": {
        "name": "Zoho", "module": zoho, "mix": {"O": 35, "N": 30, "D": 15, "P": 10, "Q": 12, "R": 8},
        "topic": "Zoho practice set",
        "exam": [("Aptitude", ["Numbers", "Reasoning"], 10, 25), ("Programs and computer science", ["Code output", "Programming", "Data structures", "Databases", "Operating systems"], 10, 35)],
        "note": "New questions of the kinds that candidates report on the web. It is not from the company, and the rounds differ from drive to drive.",
        "subjects": "C output, aptitude, databases, object-oriented programming and interview questions.",
        "rounds": [
            ("Written test", "About 1 hour, on paper or online", "Often 10 aptitude questions and 10 C programs where you write down the output. Many drives give no options."),
            ("Basic programming", "About 3 hours, around 5 programs", "Arrays, strings, matrices, patterns and brackets. Some candidates had to work without ready-made collections."),
            ("Advanced programming", "1 to 3 hours", "One larger program, for example booking and cancelling tickets with a waiting list, or a small game. Clean functions and special cases count."),
            ("Technical interview", "30 to 60 minutes", "Your projects, data structures, databases, operating systems, and a faster way for one of your programs."),
            ("HR interview", "About 30 minutes", "Yourself, your plans, and why you want to join."),
        ],
        "tips": ["Trace small C programs on paper every day, without a computer.", "Write arrays, strings and sorting yourself, without library functions.",
                 "Once a week, write a booking program from zero in 2 hours.", "Practice one SQL query with a group and one with a join each day."],
        "leetcode": [(54, "Spiral Matrix", "spiral-matrix", "medium"), (394, "Decode String", "decode-string", "medium"), (1344, "Angle Between Hands of a Clock", "angle-between-hands-of-a-clock", "medium"), (20, "Valid Parentheses", "valid-parentheses", "easy"),
                     (49, "Group Anagrams", "group-anagrams", "medium"), (56, "Merge Intervals", "merge-intervals", "medium"), (6, "Zigzag Conversion", "zigzag-conversion", "medium"), (48, "Rotate Image", "rotate-image", "medium"),
                     (179, "Largest Number", "largest-number", "medium"), (739, "Daily Temperatures", "daily-temperatures", "medium"), (283, "Move Zeroes", "move-zeroes", "easy"), (227, "Basic Calculator II", "basic-calculator-ii", "medium")],
        "sources": [("Zoho rounds, placementpreparation.io", PREP), ("Interview experience 2022, GeeksforGeeks", GFG), ("Interview experience, set 30, GeeksforGeeks", "https://www.geeksforgeeks.org/zoho-interview-experience-set-30-off-campus-software-developer/"),
                    ("Zoho topics, FACE Prep", "https://faceprep.in/article/zoho-interview-questions-for-zoho-interview-process-face-prep/"), ("LeetCode problems reported for Zoho, talentd.in", "https://www.talentd.in/dsa-corner/companies/interview-questions/zoho")],
        "challenges": ["letter-triangle", "triangular-matrix", "max-min-order", "two-digit-numbers", "repair-brackets", "numbers-then-signs", "spiral-walk", "unfold-text", "seat-booking"],
    },
    "amazon": {
        "name": "Amazon", "module": amazon, "mix": {"D": 45, "O": 22, "N": 20, "R": 16, "P": 10, "Q": 5, "S": 5},
        "topic": "Amazon practice set",
        "exam": [("Data structures and algorithms", ["Data structures", "Programming"], 12, 16), ("Code output", ["Code output"], 5, 10), ("Numbers and reasoning", ["Numbers", "Reasoning"], 8, 10)],
        "note": "New questions of the kinds that candidates report on the web. It is not from the company, and the rounds differ from drive to drive.",
        "subjects": "Data structures, algorithms, running time, Python output and Leadership Principles.",
        "rounds": [
            ("Online test", "90 to 120 minutes", "Usually 2 coding problems, a work simulation and questions about your work style. Some drives also have a part where you find mistakes in code."),
            ("Technical interview 1", "45 to 60 minutes", "One medium problem about data structures. You explain the time and the memory. Then one or two questions about your past work."),
            ("Technical interview 2", "45 to 60 minutes", "One harder problem, plus questions about the Leadership Principles."),
            ("Last interview", "About 60 minutes", "Mostly Leadership Principles, with many follow-up questions about one real story."),
        ],
        "tips": ["Learn patterns, not single problems: window, two pointers, search in a grid, heap, binary search.", "Solve two medium problems in 70 minutes, like in the online test.",
                 "Write down 5 stories from your projects. Each one must have a result with a number.", "Speak while you code, and test with a small example at the end."],
        "leetcode": [(1, "Two Sum", "two-sum", "easy"), (3, "Longest Substring Without Repeating Characters", "longest-substring-without-repeating-characters", "medium"), (200, "Number of Islands", "number-of-islands", "medium"), (146, "LRU Cache", "lru-cache", "medium"),
                     (121, "Best Time to Buy and Sell Stock", "best-time-to-buy-and-sell-stock", "easy"), (42, "Trapping Rain Water", "trapping-rain-water", "hard"), (56, "Merge Intervals", "merge-intervals", "medium"), (347, "Top K Frequent Elements", "top-k-frequent-elements", "medium"),
                     (875, "Koko Eating Bananas", "koko-eating-bananas", "medium"), (994, "Rotting Oranges", "rotting-oranges", "medium"), (207, "Course Schedule", "course-schedule", "medium"), (23, "Merge k Sorted Lists", "merge-k-sorted-lists", "hard")],
        "sources": [("Amazon campus rounds, FACE Prep", FACE), ("Amazon India rounds, papersadda.com", "https://papersadda.com/article/amazon-india-placement-papers-2026/"), ("Leadership Principles, Amazon", "https://www.aboutamazon.com/about-us/leadership-principles"),
                    ("LeetCode problems reported for Amazon, talentd.in", "https://www.talentd.in/dsa-corner/companies/interview-questions/amazon")],
        "challenges": ["budget-pair", "best-deal", "no-repeat-part", "storage-areas", "join-times", "popular-products", "packing-speed", "small-memory", "water-between-walls"],
    },
    "tcs": {
        "name": "TCS", "module": tcs, "mix": {"N": 40, "E": 25, "R": 25, "P": 8, "D": 6, "Q": 6, "O": 8},
        "topic": "TCS practice set",
        "exam": [("Numbers", ["Numbers"], 20, 25), ("English", ["English"], 25, 25), ("Reasoning", ["Reasoning"], 20, 25)],
        "note": "New questions of the kinds that the test pattern on the web describes. It is not from the company, and the pattern can change. Check your invitation.",
        "subjects": "Numbers, English, reasoning, C output, programming basics and interview questions.",
        "rounds": [
            ("Foundation test", "About 65 questions in 75 minutes", "Numbers (20 questions), English (25) and reasoning (20), about 25 minutes for each part."),
            ("Advanced test", "About 15 questions in 25 minutes", "Harder numbers and reasoning. It is most important for the better paid Digital and Prime offers."),
            ("Coding", "2 or 3 programs in 90 minutes", "You can use C, C++, Java or Python. The websites do not agree on the number of programs."),
            ("Interview", "Technical, manager and HR questions, often together", "Your project, programming basics, databases, and if you would move to another city."),
        ],
        "tips": ["Do 20 number questions in 25 minutes every day, with the clock.", "Read one English article a day, and write down five new words.",
                 "Practice programs that read input and print only the result, without extra words.", "Know the basics of your project, SQL and object-oriented programming by heart."],
        "leetcode": [(1, "Two Sum", "two-sum", "easy"), (12, "Integer to Roman", "integer-to-roman", "medium"), (53, "Maximum Subarray", "maximum-subarray", "medium"), (387, "First Unique Character in a String", "first-unique-character-in-a-string", "easy"),
                     (509, "Fibonacci Number", "fibonacci-number", "easy"), (766, "Toeplitz Matrix", "toeplitz-matrix", "easy"), (9, "Palindrome Number", "palindrome-number", "easy"), (75, "Sort Colors", "sort-colors", "medium"),
                     (176, "Second Highest Salary", "second-highest-salary", "medium"), (189, "Rotate Array", "rotate-array", "medium"), (283, "Move Zeroes", "move-zeroes", "easy"), (1331, "Rank Transform of an Array", "rank-transform-of-an-array", "easy")],
        "sources": [("TCS NQT syllabus, PrepInsta", "https://prepinsta.com/tcs-nqt/syllabus/"), ("TCS NQT test pattern, placementpreparation.io", "https://www.placementpreparation.io/tcs-nqt/syllabus-and-test-pattern/"),
                    ("LeetCode problems reported for TCS, talentd.in", "https://www.talentd.in/dsa-corner/companies/interview-questions/tcs")],
        "challenges": ["two-table-sizes", "parking-fee", "turn-list", "empty-to-end", "mixed-series", "primes-between", "other-base", "busiest-moment", "digit-sum-order"],
    },
    "microsoft": {
        "name": "Microsoft", "module": microsoft, "mix": {"D": 40, "O": 20, "S": 18, "W": 14, "Q": 12, "P": 12, "N": 8, "R": 5},
        "topic": "Microsoft practice set",
        "exam": [("Data structures and algorithms", ["Data structures", "Programming"], 12, 16), ("Systems and databases", ["Operating systems", "Networks", "Databases"], 8, 9), ("Code output", ["Code output"], 5, 10)],
        "note": "New questions of the kinds that candidates report on the web. It is not from the company, and the rounds differ from drive to drive.",
        "subjects": "Data structures, algorithms, operating systems, networks, C and Python output, and interview questions.",
        "rounds": [
            ("Online test", "60 to 90 minutes", "2 or 3 coding problems about arrays, strings, trees, graphs and dynamic programming."),
            ("Technical interview 1", "One or two problems", "You write clean code and explain the time and the memory."),
            ("Technical interview 2", "A harder problem and your projects", "Data structures, object-oriented programming and the design of a few classes."),
            ("Technical interview 3", "Only for some roles", "A small system design, or questions about the role."),
            ("Last interview", "With a senior manager", "Solving problems, working with others, and how you learn from mistakes."),
        ],
        "tips": ["Solve trees, linked lists and matrices until you can write them without help.", "Solve two medium problems in 75 minutes, like in the online test.",
                 "Say your test cases aloud before you say that you are finished.", "Draw the classes of one small system each week: garage, lift, library."],
        "leetcode": [(3, "Longest Substring Without Repeating Characters", "longest-substring-without-repeating-characters", "medium"), (146, "LRU Cache", "lru-cache", "medium"), (56, "Merge Intervals", "merge-intervals", "medium"), (74, "Search a 2D Matrix", "search-a-2d-matrix", "medium"),
                     (200, "Number of Islands", "number-of-islands", "medium"), (169, "Majority Element", "majority-element", "easy"), (73, "Set Matrix Zeroes", "set-matrix-zeroes", "medium"), (48, "Rotate Image", "rotate-image", "medium"),
                     (79, "Word Search", "word-search", "medium"), (110, "Balanced Binary Tree", "balanced-binary-tree", "easy"), (25, "Reverse Nodes in k-Group", "reverse-nodes-in-k-group", "hard"), (76, "Minimum Window Substring", "minimum-window-substring", "hard")],
        "sources": [("Microsoft rounds, Unstop", "https://unstop.com/blog/microsoft-recruitment-process"), ("LeetCode problems reported for Microsoft, talentd.in", "https://www.talentd.in/dsa-corner/companies/interview-questions/microsoft")],
        "challenges": ["words-backwards", "turn-picture", "clear-lines", "next-larger", "tree-by-levels", "fewest-coins", "shortest-way", "hidden-word", "task-order"],
    },
    "infosys": {
        "name": "Infosys", "module": infosys, "mix": {"R": 35, "N": 30, "E": 30, "P": 18, "O": 15, "Q": 10, "D": 8},
        "topic": "Infosys practice set",
        "exam": [("Reasoning", ["Reasoning"], 15, 25), ("Numbers", ["Numbers", "Probability"], 10, 35), ("English", ["English"], 20, 20), ("Pseudo code", ["Code output", "Programming", "Data structures"], 5, 10), ("Puzzles", ["Reasoning", "Numbers"], 4, 10)],
        "note": "New questions of the kinds that websites describe. It is not from the company. The websites do not agree on the test, and it changes between drives, so check your invitation.",
        "subjects": "Reasoning, numbers, English, pseudo code, databases and interview questions.",
        "rounds": [
            ("Online test", "About 100 minutes in most reports", "Reasoning, numbers, English, pseudo code and puzzles. Some websites name three parts, others five or seven. Some drives also ask for a short text."),
            ("Coding", "For the better paid roles", "Specialist roles have an extra test with programs."),
            ("Interview", "Technical and HR questions, often together", "Your project, one language, databases, and simple programs on paper."),
        ],
        "tips": ["Solve 15 reasoning questions in 25 minutes every day.", "Learn the short ways for percent, ratio, time and work first. They return in every test.", "Trace five small programs a day on paper."],
        "leetcode": [], "sources": [("Infosys test pattern, placementpreparation.io", "https://www.placementpreparation.io/infosys/syllabus-and-test-pattern/"), ("Infosys syllabus, PrepInsta", "https://prepinsta.com/infosys-syllabus/"), ("Infosys test pattern, DesignGurus", "https://www.designgurus.io/answers/detail/what-is-the-infosys-online-test-pattern")],
        "challenges": ["coupon-stack", "even-odd-places", "common-divisor"],
    },
    "wipro": {
        "name": "Wipro", "module": wipro, "mix": {"E": 35, "N": 30, "R": 28, "P": 16, "O": 16, "D": 8, "Q": 8, "S": 4, "W": 4},
        "topic": "Wipro practice set",
        "exam": [("Numbers", ["Numbers", "Probability"], 16, 16), ("Reasoning", ["Reasoning"], 14, 14), ("English", ["English"], 18, 18), ("Programming basics", ["Programming", "Code output", "Data structures", "Databases"], 10, 12)],
        "note": "New questions of the kinds that websites describe. It is not from the company. The websites do not agree on the test, and it changes between drives, so check your invitation.",
        "subjects": "Numbers, English, reasoning, programming basics, an essay and interview questions.",
        "rounds": [
            ("Aptitude", "About 48 minutes", "Numbers, reasoning and English."),
            ("Essay", "About 20 minutes", "One topic. Grammar and a clear order of ideas count."),
            ("Coding", "About 60 minutes", "Two programs in Java, C, C++ or Python."),
            ("Interviews", "Technical, then HR", "Projects, basics of one language, databases and your plans."),
        ],
        "tips": ["Write one essay of 200 words every third day, with a clock.", "Do the aptitude parts at one minute for each question.", "Solve one easy and one medium program each day."],
        "leetcode": [], "sources": [("Wipro NTH test pattern, DesignGurus", "https://www.designgurus.io/answers/detail/what-is-the-wipro-elite-nth-test-pattern"), ("Wipro test dates and pattern, FACE Prep", "https://faceprep.in/article/wipro-nlth-2026-registration-dates-and-test-pattern/"), ("Wipro NTH, GUVI", "https://www.guvi.in/blog/what-is-wipro-elite-nth/")],
        "challenges": ["string-weight", "two-day-sales", "last-letters"],
    },
    "accenture": {
        "name": "Accenture", "module": accenture, "mix": {"E": 30, "R": 30, "N": 28, "P": 20, "O": 16, "W": 12, "Q": 8, "D": 6},
        "topic": "Accenture practice set",
        "exam": [("English", ["English"], 17, 17), ("Reasoning", ["Reasoning"], 17, 17), ("Numbers", ["Numbers", "Probability"], 16, 16), ("Technical", ["Programming", "Code output", "Networks", "Databases", "Data structures"], 40, 40)],
        "note": "New questions of the kinds that websites describe. It is not from the company. The websites do not agree on the test, and it changes between drives, so check your invitation.",
        "subjects": "English, reasoning, numbers, pseudo code, networks, cloud basics and interview questions.",
        "rounds": [
            ("Cognitive test", "50 questions in 50 minutes in many reports", "English, reasoning and numbers."),
            ("Technical test", "40 questions in 40 minutes in many reports", "Pseudo code, networks, security, cloud and office programs."),
            ("Coding", "Usually 2 programs", "Arrays, strings and simple data structures. Some test cases can already give marks."),
            ("Communication test", "About 20 minutes, spoken to the computer", "Reading aloud, repeating sentences and short answers."),
            ("Interview", "Often together with HR questions", "Your projects, teamwork and basics."),
        ],
        "tips": ["Practice one question a minute. If you do not know it, go on.", "Learn the basics of cloud and security: ten terms each.", "Read an English text aloud for ten minutes every day."],
        "leetcode": [], "sources": [("Accenture exam pattern, papersadda.com", "https://papersadda.com/article/accenture-exam-pattern-2026/"), ("Accenture test pattern, DesignGurus", "https://www.designgurus.io/answers/detail/what-is-the-accenture-assessment-test-pattern"), ("Accenture syllabus, placementpreparation.io", "https://www.placementpreparation.io/blog/accenture-syllabus-and-test-pattern/")],
        "challenges": ["rat-food", "small-large-sum", "balance-point"],
    },
    "cognizant": {
        "name": "Cognizant", "module": cognizant, "mix": {"N": 30, "E": 30, "R": 28, "O": 22, "P": 16, "Q": 14, "D": 8},
        "topic": "Cognizant practice set",
        "exam": [("Numbers", ["Numbers", "Probability"], 10, 14), ("Reasoning", ["Reasoning"], 10, 14), ("English", ["English"], 5, 7), ("Programs and databases", ["Code output", "Programming", "Databases", "Data structures"], 20, 25)],
        "note": "New questions of the kinds that websites describe. It is not from the company. The websites do not agree on the test, and it changes between drives, so check your invitation.",
        "subjects": "Numbers, English, reasoning, SQL, programming and interview questions.",
        "rounds": [
            ("Aptitude", "25 to 30 questions in about 35 minutes in some reports", "Numbers, reasoning and English. Some drives add games."),
            ("Communication", "Up to one hour in some reports", "Reading, repeating, putting sentences in order and short talks."),
            ("Technical test", "Depends on the role", "Programs and SQL in one group of subjects, for example Java or Python."),
            ("Interview", "Technical and HR questions", "Your project, joins, one language and your plans."),
        ],
        "tips": ["Write three SQL queries a day: one filter, one group, one join.", "Repeat long English sentences after listening once.", "Solve numbers without a calculator."],
        "leetcode": [], "sources": [("Cognizant GenC pattern, DesignGurus", "https://www.designgurus.io/answers/detail/what-is-the-cognizant-genc-test-pattern"), ("Cognizant aptitude, FACE Prep", "https://www.faceprep.in/article/cognizant-aptitude-questions-for-cognizant-aptitude-test-2019/"), ("Cognizant GenC syllabus, PrepInsta", "https://prepinsta.com/cognizant-genc/syllabus/")],
        "challenges": ["attendance-streak", "price-gap", "vowel-swap"],
    },
    "capgemini": {
        "name": "Capgemini", "module": capgemini, "mix": {"P": 26, "O": 24, "D": 20, "E": 30, "R": 28, "N": 16, "Q": 8},
        "topic": "Capgemini practice set",
        "exam": [("Technical and pseudo code", ["Programming", "Code output", "Data structures", "Databases"], 40, 45), ("English", ["English"], 30, 30), ("Reasoning and numbers", ["Reasoning", "Numbers", "Probability"], 16, 20)],
        "note": "New questions of the kinds that websites describe. It is not from the company. The websites do not agree on the test, and it changes between drives, so check your invitation.",
        "subjects": "Pseudo code, programming basics, English, reasoning, numbers and interview questions.",
        "rounds": [
            ("Technical test", "About 40 questions in 40 to 50 minutes", "Pseudo code, output of programs and theory."),
            ("English", "About 30 questions in 30 minutes", "Grammar, reading and words. Many candidates find it the hardest part."),
            ("Games", "About 4 games in 25 to 30 minutes", "Memory, patterns and attention."),
            ("Interview", "Technical and HR questions", "Programs on paper, your project and your plans. Some drives also have a coding part online."),
        ],
        "tips": ["Do 10 pseudo code questions a day, with bit operations too.", "Learn 5 new English words every day and use each one in a sentence.", "Play number and memory puzzles for ten minutes a day."],
        "leetcode": [], "sources": [("Capgemini recruitment process, PrepInsta", "https://prepinsta.com/capgemini-recruitment-process/"), ("Capgemini test pattern, DesignGurus", "https://www.designgurus.io/answers/detail/what-is-the-capgemini-assessment-test-pattern"), ("Capgemini framework, FACE Prep", "https://faceprep.in/article/capgemini-exceller-assessment-framework-2026-complete-guide/")],
        "challenges": ["bit-count-order", "alternate-rows", "code-lock"],
    },
}

# A free set for everybody: the general test and the 10 daily questions are taken from it.
GENERAL = {"topic": "Placement basics", "mix": {"N": 30, "R": 30, "E": 30, "P": 16, "D": 16, "O": 16, "Q": 10, "S": 6, "W": 6},
           "about": {"explanation": "Mixed practice for every placement test: numbers, reasoning, English and computer science. The daily questions and the general test are taken from here.", "formulas": [],
                     "key_points": ["Do a few questions every day. It helps more than one long day a week.", "Read the solution also when you were right. There is often a shorter way."]}}


@lru_cache(maxsize=None)
def company_questions(key):
    """The questions that were written for this company, and then its share of the common ones."""
    company = COMPANIES[key]
    source = company["module"]
    own = build(source.MCQ, source.OUTPUT, source.NUMBERS, source.INTERVIEW, source.AREAS) + past_types(key)
    return own + deal(list(COMPANIES).index(key), company["mix"], own)


@lru_cache(maxsize=1)
def general_questions():
    return deal(len(COMPANIES), GENERAL["mix"], [])


@lru_cache(maxsize=1)
def free_samples():
    """[(name of the company, three solved questions)] that everybody may read before paying."""
    found = []
    for key, company in COMPANIES.items():
        choices = [q for q in company_questions(key) if q["section"] == "mcq"]
        choices.sort(key=lambda q: not q.get("past"))              # types from past years first
        areas, picked = set(), []
        for q in choices:                                          # three different subjects
            if q["area"] not in areas and len(picked) < 3:
                areas.add(q["area"])
                picked.append(q)
        found.append((company["name"], picked))
    return found


@lru_cache(maxsize=1)
def count_questions():
    """How many different questions all companies have together. A question of two companies counts once."""
    return len({(q["question"], q.get("code")) for key in COMPANIES for q in company_questions(key)})
