"""The Accenture practice set. The interview questions are new; the other ones come from pipeline/pool.py."""

MCQ = OUTPUT = NUMBERS = []

INTERVIEW = [
 ('Tell me about yourself.', 'Keep it to one minute: course, best project, one thing you learned in a team, and the role you want.', [('Why should we choose you?', 'Two skills that the job needs, each with one proof.')]),
 ('Why Accenture?', 'Say what you like about working with many clients and technologies, and name one field, for example cloud or data. Use a fact from its website.', [('What does a consultant do?', 'Listens to the client, finds the real problem, and helps to build and use a solution.')]),
 ('What is cloud computing? Name the three service models.', 'Computers, storage and programs are rented over the internet. IaaS gives machines, PaaS gives a place to run your code, SaaS gives finished programs such as mail.', [('What is one risk?', 'You depend on the provider and on the network, so backups and access rights are important.')]),
 ('What is phishing, and how do you protect a team?', 'A false message tries to get passwords. Teach people to check the sender and the link, use two-step login, and report strange mails.', [('What do you do if you clicked on such a link?', 'Tell the security team at once, change the password, and do not hide it.')]),
 ('What is the difference between a compiler and an interpreter?', 'A compiler translates the whole program before it runs. An interpreter reads and runs it step by step. Java uses both ideas: byte code, and then a virtual machine.', [('Which one finds a spelling mistake in a line that never runs?', 'The compiler.')]),
 ('How do agile teams work?', 'In short rounds of one to four weeks. Each round has planning, a short daily talk, a demo and a look back. The client sees progress early.', [('What is a user story?', 'One wish of a user in simple words: who wants what, and why.')]),
 ('Reverse a string without a library function. Explain your steps.', 'Two positions, one at each end. Swap the letters, move both to the middle, stop when they meet. Time O(n), and no extra text is needed.', [('How do you check for a palindrome?', 'The same walk, but compare the letters instead of swapping them.')]),
 ('A client wants a change one day before the delivery. What do you do?', 'Ask what is really needed, look at the time and the risk, talk to the team leader, and offer choices: a small part now, the rest next week. Do not promise alone.', [('And if the client gets angry?', 'Listen, repeat the problem in your own words, and say what happens next and when.')]),
 ('Describe a team in which you worked.', 'The goal, your role, one difficulty, and how the team solved it. Say “I” for your part and “we” for the result.', []),
]

ABOUT = {
    "explanation": 'Practice for the Accenture test: English, reasoning, numbers, and technical basics such as pseudo code, networks and cloud. They are new questions of the usual kinds, not real test papers.',
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ('speed in m/s = speed in km/h × 5 / 18', 'For trains and boats.'),
        ('work together = a × b / (a + b)', 'Two people who need a and b days alone.'),
    ]],
    "key_points": [
        'Many websites describe 50 cognitive questions in 50 minutes and 40 technical ones in 40 minutes. That is one minute for each question.',
        'The technical part is wide: pseudo code, networks, security, cloud and office programs.',
        'There can be a speaking test by computer. Practice reading aloud and repeating long sentences.',
        'In the coding part some test cases can give marks, so send a program that solves at least the simple cases.',
    ],
}

AREAS = {}
