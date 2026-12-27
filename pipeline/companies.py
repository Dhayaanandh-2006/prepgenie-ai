"""The companies on the Companies page. To add one: write a question file like zoho.py and add an entry here."""
from pipeline import amazon, microsoft, soliton, tcs, zoho
from pipeline.question_sets import build

GFG, PREP, FACE = "https://www.geeksforgeeks.org/zoho-interview-experience-off-campus-2022/", "https://placementpreparation.io/zoho/recruitment-process", "https://faceprep.in/article/amazon-pattern-update/"

# exam: the timed test, (part, subjects, questions, minutes)
# rounds: (name, time or size, text)   leetcode: (number, title, address on leetcode.com, level)   sources: (title, address)
COMPANIES = {
    "soliton": {
        "name": "Soliton", "module": soliton, "topic": "Soliton practice set",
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
        "name": "Zoho", "module": zoho, "topic": "Zoho practice set",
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
        "name": "Amazon", "module": amazon, "topic": "Amazon practice set",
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
        "name": "TCS", "module": tcs, "topic": "TCS practice set",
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
        "name": "Microsoft", "module": microsoft, "topic": "Microsoft practice set",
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
}


def company_questions(key):
    source = COMPANIES[key]["module"]
    return build(source.MCQ, source.OUTPUT, source.NUMBERS, source.INTERVIEW, source.AREAS)
