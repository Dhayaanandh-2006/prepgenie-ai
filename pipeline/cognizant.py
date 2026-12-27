"""The Cognizant practice set. The interview questions are new; the other ones come from pipeline/pool.py."""

MCQ = OUTPUT = NUMBERS = []

INTERVIEW = [
 ('Tell me about yourself and your best project.', 'Two sentences about you, then the project: problem, your part, tools, result. End with what you would do better today.', [('Which part of the project did you write alone?', 'Name it exactly, and be ready to explain the code.')]),
 ('Why Cognizant?', 'Name a field in which it works, for example health care or banking, and say why it interests you. Check the fact before.', [('What do you expect in the first year?', 'To learn, to get feedback, and to finish real tasks.')]),
 ('Write a query for the highest salary in each department.', 'SELECT dept, MAX(salary) FROM employee GROUP BY dept. If the name is wanted too, join this result with the table on department and salary.', [('What changes if two people have the same highest salary?', 'The join gives both of them. That is usually wanted.')]),
 ('What are the different joins in SQL?', 'INNER keeps rows with a partner. LEFT keeps all rows of the left table, RIGHT of the right one, FULL of both. CROSS joins every row with every other one.', [('How do you find customers without an order?', 'LEFT JOIN the orders and keep the rows in which the order number IS NULL.')]),
 ('What is the difference between an abstract class and an interface?', 'An abstract class can hold fields and finished methods, and a class extends only one. An interface describes what a class can do, and a class may have several.', [('Give an example of both.', 'Abstract class: Vehicle with a speed. Interface: Payable for everything that can be paid.')]),
 ('What is exception handling? Why not just check everything with if?', 'An error is thrown and caught in one place, so the normal steps stay readable. finally runs in any case, for example to close a file.', [('What is wrong with an empty catch block?', 'The error disappears, and nobody can find the reason later.')]),
 ('How do you find repeated numbers in a list?', 'Walk once and put each number into a set. If it is already there, it is repeated. Time O(n), memory O(n).', [('And without extra memory?', 'Sort first. Then equal numbers stand next to each other.')]),
 ('You have two tasks and both are urgent. How do you decide?', 'Ask who is waiting and what happens if it is late. Do the one with the larger harm first, and tell the other person at once when to expect theirs.', [('How do you keep an overview?', 'A short list with dates, checked every morning.')]),
 ('What is your weakness?', 'A real one that does not break the job, and what you do about it. Example: I spoke too little in meetings, so now I prepare one question for each.', []),
]

ABOUT = {
    "explanation": 'Practice for the Cognizant GenC test: numbers, reasoning, English, databases and programming. They are new questions of the usual kinds, not real test papers.',
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ('average speed there and back = 2ab / (a + b)', 'a and b are the two speeds.'),
        ('C(n, r) = n! / (r! × (n − r)!)', 'Number of ways to choose r of n things.'),
    ]],
    "key_points": [
        'The pattern changes between drives: some have games, a speaking test or a coding part. Read your invitation.',
        'SQL is a good subject here. Write queries by hand every day.',
        'In the English part, listen first and then speak clearly. Speed is not important.',
        'Learn one language well, with arrays, strings and functions.',
    ],
}

AREAS = {}
