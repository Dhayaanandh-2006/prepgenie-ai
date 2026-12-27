"""The Infosys practice set. The interview questions are new; the other ones come from pipeline/pool.py."""

MCQ = OUTPUT = NUMBERS = []

INTERVIEW = [
 ('Tell me about yourself.', 'Name, course, your strongest subject, and one project with its result. End with why this job fits. Practice it until it takes about one minute.', [('What is not on your resume?', 'One true thing that shows how you work, for example a team that you led.')]),
 ('Why do you want to join Infosys?', 'Use facts that you checked yourself, for example its long training for new people in Mysuru. Connect it with a skill that you want to learn.', [('Would you sign a service agreement?', 'Ask for the length and the rules first, then answer honestly.')]),
 ('What is the difference between a list and a tuple in Python?', 'A list can change, a tuple cannot. So a tuple can be a key of a dictionary, and it says to the reader that the values stay fixed.', [('When would you use a set?', 'For fast checks if something is there, and to remove repeated values.')]),
 ('Explain normalization with an example.', 'A table with orders repeats the address of a customer in every row. We put the customers into their own table and keep only the customer number in the orders. Then an address is changed in one place.', [('Is more normalization always better?', 'No. Reports may need many joins. Sometimes a copy is kept on purpose for speed.')]),
 ('Write the logic to check if a number is prime.', 'Numbers below 2 are not prime. Try every divisor from 2 up to the square root of n. If one divides n, it is not prime. Time O(√n).', [('Why only up to the square root?', 'A larger divisor would have a partner that is smaller than the root, and that one was already tried.')]),
 ('What is an interface, and why is it useful?', 'It says which methods a class must have, but not how they work. A program can use any class that fits, for example card or UPI for a payment.', [('Can a Java class implement two interfaces?', 'Yes, but it can extend only one class.')]),
 ('How would you find the second largest number of a list in one walk?', 'Keep two values, largest and second. If a number is larger than the largest, the old largest becomes the second. Else if it is between them, it becomes the second.', [('What about repeated numbers?', 'Skip a number that is equal to the largest one.')]),
 ('You must learn a new language in two weeks for a project. What is your plan?', 'Basics in two days, then one small program each day, then a small copy of the real task. Ask a colleague to look at the code early.', [('Tell me about something that you learned quickly before.', 'Say what it was, how long it took, and what you built with it.')]),
 ('Do you have questions for us?', 'Ask something real, for example what the first three months look like, or what makes a new person successful in the team.', []),
]

ABOUT = {
    "explanation": 'Practice for the Infosys test: reasoning, numbers, English, pseudo code and puzzles. They are new questions of the usual kinds, not real test papers.',
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ('speed in m/s = speed in km/h × 5 / 18', 'For trains and boats.'),
        ('work together = a × b / (a + b)', 'Two people who need a and b days alone.'),
    ]],
    "key_points": [
        'Reasoning and English count as much as numbers. Do not leave them for the last day.',
        'Read pseudo code like a computer: write a small table with the value of each variable.',
        'Each part can have its own cut-off, so do not skip one part.',
        'If there is no minus for wrong answers, answer everything. Check this in your test.',
    ],
}

AREAS = {}
