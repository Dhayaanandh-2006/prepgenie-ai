"""The Capgemini practice set. The interview questions are new; the other ones come from pipeline/pool.py."""

MCQ = OUTPUT = NUMBERS = []

INTERVIEW = [
 ('Tell me about yourself.', 'One minute: studies, strongest skill with proof, one project, and why you like to solve problems with software.', [('What do you do outside of college?', 'One activity, and what it taught you.')]),
 ('Why Capgemini?', 'Name one thing from its website that is true and that fits you, for example engineering projects for factories or cars. Say what you want to learn there.', [('Would you move to another city?', 'Answer honestly and clearly.')]),
 ('What does this pseudo code do: set a = a ^ b, b = a ^ b, a = a ^ b?', 'It swaps two whole numbers without a third variable. After the second step b holds the old a, and after the third one a holds the old b.', [('Would you use it in real code?', 'No. A third variable is easier to read and just as fast.')]),
 ('What is recursion? What must every recursive function have?', 'A function that calls itself for a smaller problem. It needs a base case that ends the calls. Without it the stack overflows.', [('When is a loop better?', 'For long, simple repeats, because a loop needs no extra stack.')]),
 ('Explain call by value and call by reference.', "By value the function gets a copy, so the caller's variable stays the same. By reference it gets the variable itself, or its address, and can change it.", [('How does C change a variable of the caller?', 'With a pointer.')]),
 ('What is a linked list, and when is it better than an array?', 'Nodes that each point to the next one. Adding at the front is O(1). An array is better for reading item number i, because it is O(1) there.', [('How do you find a loop in it?', 'A slow and a fast pointer. If they meet, there is a loop.')]),
 ('What are the pillars of object-oriented programming?', 'Encapsulation, abstraction, inheritance and polymorphism. Give one short example for each from the same story, for example a bank account.', [('Which one helps most when a new payment type is added?', 'Polymorphism: the new class fits in without changing the old code.')]),
 ('Tell me about a conflict in your team.', 'What both sides wanted, how you listened to them, the agreement, and what came out. Do not blame anybody.', [('What would you do earlier next time?', 'Agree on roles and dates in the first meeting.')]),
 ('Where do you see yourself in three years?', 'A developer who can lead a small part of a project. Name one skill that you will learn for it.', []),
]

ABOUT = {
    "explanation": 'Practice for the Capgemini test: pseudo code, programming basics, English, reasoning and games. They are new questions of the usual kinds, not real test papers.',
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ('speed in m/s = speed in km/h × 5 / 18', 'For trains and boats.'),
        ('work together = a × b / (a + b)', 'Two people who need a and b days alone.'),
    ]],
    "key_points": [
        'Many websites describe about 40 technical questions with pseudo code first, then English, then games.',
        'For pseudo code: know loops, arrays, recursion and bit operations such as &, | and ^.',
        'The games test memory, patterns and attention. Sleep well and practice puzzles with a clock.',
        'A cut-off in one part can end the test, so do not neglect English.',
    ],
}

AREAS = {}
