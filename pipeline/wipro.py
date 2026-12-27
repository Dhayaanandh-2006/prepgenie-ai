"""The Wipro practice set. The interview questions are new; the other ones come from pipeline/pool.py."""

MCQ = OUTPUT = NUMBERS = []

INTERVIEW = [
 ('Introduce yourself in two minutes.', 'Studies, two skills with proof, one project, one hobby that says something about you. Speak slowly and stop on time.', [('What is your biggest strength?', 'Name one and prove it with a short story.')]),
 ('What do you know about Wipro?', 'Say two or three facts that you read on its website this week, for example its services and one recent project. Do not guess numbers.', [('Who are its competitors?', 'Other IT service companies, such as TCS, Infosys and HCLTech.')]),
 ('Write an essay: Does technology make students lazy?', 'Start with your opinion in one sentence. Then one reason for it with an example, one point of the other side, and an end that says what students should do. Short sentences, no slang.', [('How do you check your essay?', 'Look at the verbs, the articles and the full stops. Then count if every paragraph has one idea.')]),
 ('What is the difference between a stack and a queue? Give a real use of each.', 'A stack gives back the last item first: undo in an editor. A queue gives back the first item first: jobs of a printer.', [('How do you build a stack with an array?', 'Keep the index of the top. Push adds one, pop takes one away. Check for full and empty.')]),
 ('What happens when you type a web address and press Enter?', 'DNS finds the IP address. The browser opens a TCP connection, and TLS for https. It sends a GET request. The server answers with HTML, and the browser loads the pictures and scripts and draws the page.', [('What if the DNS server does not answer?', 'The page does not open by name, although the server may work.')]),
 ('Explain testing: what are black box and white box tests?', 'Black box: you know only inputs and outputs. White box: you see the code and test each path.', [('Who writes unit tests?', 'Usually the developers, because they know the code.')]),
 ('What is a primary key and what is a foreign key?', 'The primary key names each row of its own table. A foreign key holds the primary key of another table, so the rows are connected.', [('Can a foreign key be NULL?', 'Yes, if the connection is optional.')]),
 ('Tell me about a time when you failed.', 'Choose a real, small failure. Say what happened, what was your part, what you changed, and how it went the next time.', [('What would your team say about it?', 'Be honest and stay polite about the others.')]),
 ('Are you fine with any location and with shifts?', 'Say yes only if it is true. If there is a limit, tell it in one sentence and give the reason.', []),
]

ABOUT = {
    "explanation": 'Practice for the Wipro test: numbers, reasoning, English, programming basics and an essay. They are new questions of the usual kinds, not real test papers.',
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ('average speed there and back = 2ab / (a + b)', 'a and b are the two speeds.'),
        ('C(n, r) = n! / (r! × (n − r)!)', 'Number of ways to choose r of n things.'),
    ]],
    "key_points": [
        'The websites describe about 48 minutes of aptitude, a 20-minute essay and two programs in 60 minutes.',
        'For the essay: 5 minutes to plan, 12 to write, 3 to read it again. Four short paragraphs are enough.',
        'Choose the language that you know best for the programs, and use the same one all the time.',
        'Test your program with 0, 1 and the largest input.',
    ],
}

AREAS = {}
