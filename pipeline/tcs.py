"""The TCS practice set. New questions of the kinds that the test pattern on the web describes. None is copied."""

MCQ = [
 ("easy", "Choose the right word: “Each of the students ___ a laptop.”", "has", "“Each” is singular, so it needs “has”. The word “students” does not decide.",
  [("have", "This fits “all students”, not “each”."), ("are having", "“Each” is singular, and owning something is not said with -ing."), ("were", "“Were a laptop” has no sense here.")]),
 ("easy", "Choose the right word: “She has been working here ___ 2021.”", "since", "“Since” names the start of the time.",
  [("for", "“For” needs a length, for example “for five years”."), ("from", "“From” usually needs an end: from 2021 to 2023."), ("during", "“During” means within a time that has a name, such as “during the summer”.")]),
 ("medium", "Which word is closest to “meticulous”?", "Very careful", "A meticulous person checks every small detail.",
  [("Very fast", "Careful work is often slow."), ("Friendly", "It describes how somebody works, not how kind they are."), ("Careless", "This is the opposite.")]),
 ("medium", "Which sentence is correct?", "Neither the manager nor the workers were present.", "With “neither … nor”, the verb follows the nearer word: workers were.",
  [("Neither the manager nor the workers was present.", "“Workers” is plural, so “was” is wrong."), ("Neither the manager or the workers were present.", "“Neither” goes with “nor”."), ("Neither the manager nor the workers is present.", "“Workers” is plural, so “is” is wrong.")]),
 ("easy", "What comes next: AZ, BY, CX, … ?", "DW", "The first letter goes forward, the second one goes back.",
  [("DV", "The second letter goes back only one step: X, then W."), ("EW", "The first letter goes only one step: C, then D."), ("DX", "The second letter must change too.")]),
 ("easy", "In a code, MANGO is written NBOHP. How is APPLE written?", "BQQMF", "Every letter moves one place forward.",
  [("ZOOKD", "Here every letter moves back."), ("BQQLF", "L must become M."), ("CRRNG", "Here every letter moves two places.")]),
 ("medium", "Ravi points to a photo of a girl: “She is the daughter of my father's father's only son.” Who is she?", "His sister", "The only son of his father's father is his own father. The daughter of his father is his sister.",
  [("His cousin", "Then his father would need a brother or sister, and “only son” leaves no uncle."), ("His aunt", "An aunt would be the daughter of his grandfather."), ("His mother", "She is not the daughter of his father.")]),
 ("easy", "A man walks 3 km to the north and then 4 km to the east. How far is he from the start, and in which direction?", "5 km, north-east", "The way makes a right angle: √(9 + 16) = 5.",
  [("7 km, north-east", "7 km is the length of the walk, not the distance."), ("5 km, south-west", "From the end, the start lies in the south-west."), ("1 km, east", "The two parts do not go against each other.")]),
 ("medium", "All pens are tools. Some tools are red. What is certain?", "Nothing certain follows about red pens", "The red tools can all be other tools.",
  [("Some pens are red", "It is possible, but not certain."), ("No pen is red", "It is possible, but not certain."), ("All tools are pens", "The first sentence works only in one direction.")]),
 ("medium", "Five friends sit in a row. E is at the left end and C at the right end. A sits directly to the left of B. D sits directly between B and C. Who is in the middle?", "B", "The order is E A B D C.",
  [("A", "A is second from the left."), ("D", "D is fourth."), ("E", "E is at the left end.")]),
 ("easy", "What happens when a function calls itself and never stops?", "The stack gets full and the program ends with an error", "Every call needs a new place on the stack.",
  [("The compiler always refuses it", "It can at most give a warning."), ("It works like a normal endless loop and needs no memory", "In general each open call keeps its memory."), ("The function returns 0", "It never comes to a return.")]),
 ("medium", "Which way of sorting needs O(n log n) even in the worst case?", "Merge sort", "It always cuts the list in halves and joins them in n steps per level.",
  [("Bubble sort", "It needs O(n²)."), ("Simple quick sort", "With bad pivots it needs O(n²)."), ("Insertion sort", "A list in the wrong order needs O(n²).")]),
 ("medium", "Which SQL command removes all rows quickly, keeps the table, and cannot have a WHERE?", "TRUNCATE", "It empties the whole table at once.",
  [("DELETE", "DELETE can have a WHERE."), ("DROP", "DROP removes the table too."), ("ALTER", "ALTER changes the columns.")]),
 ("easy", "Data is private, and other classes use it only through methods. What is this called?", "Encapsulation", "The class protects its own data.",
  [("Inheritance", "This means that a class takes over parts of another one."), ("Polymorphism", "This means one name with different behaviour."), ("Compilation", "This is the translation of the program.")]),
 ("easy", "What is typical for agile work?", "Short rounds, and feedback after each one", "The team shows a small finished part often and changes the plan if needed.",
  [("The whole plan is fixed at the start", "This is the waterfall way."), ("Testing starts only after everything is built", "In agile work every round has tests."), ("The customer sees only the end result", "The customer gives feedback all the time.")]),
 ("easy", "What is true for a primary key?", "It is different in every row and never empty", "This way each row can be found for certain.",
  [("A table can have several primary keys", "There is only one, but it can use several columns."), ("It must be a number", "A text also works."), ("It may be NULL once", "NULL is not allowed.")]),
]

OUTPUT = [
 ("easy", "int i, s = 0;\nfor (i = 1; i <= 10; i += 3)\n    s += i;\nprintf(\"%d %d\", s, i);", "22 13", "i takes the values 1, 4, 7 and 10. After the last round it becomes 13, and the loop ends.", [("i = 1, 4, 7, 10", "s = 22", ""), ("i = 13", "", "13 <= 10 is false")]),
 ("medium", "int a = 10;\nif (a = 5)\n    printf(\"yes %d\", a);\nelse\n    printf(\"no %d\", a);", "yes 5", "a = 5 is not a test. It puts 5 into a, and 5 counts as true.", [("a = 5", "a = 5", "value 5, so true")]),
 ("easy", "int n = 5;\ndo {\n    printf(\"%d \", n);\n    n -= 2;\n} while (n > 0);", "5 3 1", "do-while runs the block first and tests after it.", [("n = 5", "prints 5", ""), ("n = 3", "prints 3", ""), ("n = 1", "prints 1", ""), ("n = -1", "", "ends")]),
 ("easy", "int a[5] = {1, 2};\nint sum = 0;\nfor (int i = 0; i < 5; i++)\n    sum += a[i];\nprintf(\"%d %d\", sum, a[4]);", "3 0", "C fills the missing values of the array with 0.", [("a", "1 2 0 0 0", ""), ("sum", "3", "")]),
 ("medium", "int g(int a, int b) {\n    return b == 0 ? a : g(b, a % b);\n}\n---\nprintf(\"%d\", g(48, 18));", "6", "This is Euclid's way to find the largest common divisor.", [("g(48, 18)", "g(18, 12)", ""), ("g(18, 12)", "g(12, 6)", ""), ("g(12, 6)", "g(6, 0)", ""), ("g(6, 0)", "6", "")]),
]

NUMBERS = [
 ("easy", "A train is 150 m long and passes a pole in 9 seconds. What is its speed in km/h?", "speed = length / time × 3.6", {"3.6": "changes m/s into km/h"}, ["150 / 9 = 16.67 m/s", "16.67 × 3.6 = 60 km/h"], "150 / 9 * 3.6", "km/h"),
 ("easy", "The HCF of two numbers is 12 and their LCM is 180. One number is 36. What is the other one?", "a × b = HCF × LCM", {"a, b": "the two numbers"}, ["12 × 180 = 2160", "2160 / 36 = 60"], "12 * 180 / 36", ""),
 ("medium", "What is the remainder when 7¹⁰⁰ is divided by 5?", "the remainders of 7ⁿ repeat after 4 steps", {"n": "power"}, ["7, 49, 343, 2401 give the remainders 2, 4, 3, 1", "100 is a multiple of 4", "So the remainder is 1"], "7**4 % 5", ""),
 ("medium", "Pipe A fills a tank in 20 minutes and pipe B in 30 minutes. Pipe C empties it in 60 minutes. All three are open. After how many minutes is the empty tank full?", "1/t = 1/20 + 1/30 − 1/60", {"t": "time in minutes"}, ["3/60 + 2/60 − 1/60 = 4/60", "t = 60 / 4 = 15"], "1 / (1/20 + 1/30 - 1/60)", "min"),
 ("easy", "₹5000 is saved for 2 years at 8% per year. By how much is the compound interest higher than the simple interest?", "difference = P × (r/100)²", {"P": "money at the start", "r": "interest in percent"}, ["Only for 2 years", "5000 × 0.08² = 32"], "5000 * 0.08**2", "₹"),
 ("medium", "A boat needs 2 hours for 12 km down a river and 3 hours for the way back. How fast is the river, in km/h?", "river = (down − up) / 2", {"down, up": "speeds of the boat in km/h"}, ["Down: 12 / 2 = 6", "Up: 12 / 3 = 4", "(6 − 4) / 2 = 1"], "(12/2 - 12/3) / 2", "km/h"),
 ("medium", "A puts ₹4000 into a shop for 12 months and B puts in ₹6000 for 6 months. The profit is ₹8400. How much does A get?", "share = money × months", {}, ["A: 4000 × 12 = 48000", "B: 6000 × 6 = 36000", "A gets 48/84 × 8400 = 4800"], "8400 * 48000 / (48000 + 36000)", "₹"),
 ("medium", "A shop takes 20% off a price, and then 10% off the new price. How much percent is this together?", "together = a + b − ab/100", {"a, b": "the two discounts"}, ["100 becomes 80", "80 becomes 72", "Together 28%, and not 30%"], "20 + 10 - 20 * 10 / 100", "%"),
 ("medium", "Two dice are thrown. What is the chance in percent that the sum is 9?", "P = good cases / all cases", {}, ["3+6, 4+5, 5+4, 6+3: 4 cases", "All cases: 36", "4/36 = 11.11%"], "4 / 36 * 100", "%"),
 ("easy", "What is the median of 21, 3, 12, 7, 15, 8?", "median = middle of the sorted list", {}, ["Sorted: 3 7 8 12 15 21", "Two middle numbers: 8 and 12", "(8 + 12) / 2 = 10"], "(8 + 12) / 2", ""),
 ("hard", "A team of 3 is chosen from 5 men and 4 women. In how many ways, if at least one woman must be in it?", "ways = C(9, 3) − C(5, 3)", {"C(5, 3)": "teams with men only"}, ["All teams: 84", "Teams without a woman: 10", "84 − 10 = 74"], "comb(9, 3) - comb(5, 3)", ""),
 ("medium", "What is the last digit of 3⁴⁷?", "the last digits of 3ⁿ repeat: 3, 9, 7, 1", {"n": "power"}, ["47 = 4 × 11 + 3", "The third digit in the row is 7"], "3**(47 % 4) % 10", ""),
 ("medium", "Tea for ₹120 per kg is mixed with tea for ₹180 per kg. 50 kg of the mixture cost ₹156 per kg. How many kg are from the ₹180 tea?", "part = (mixture − cheap) / (dear − cheap)", {"part": "part of the dear tea"}, ["(156 − 120) / (180 − 120) = 0.6", "0.6 × 50 = 30 kg"], "(156 - 120) / (180 - 120) * 50", "kg"),
 ("easy", "What is the sum of the first 30 odd numbers?", "sum = n²", {"n": "how many odd numbers"}, ["1 = 1², 1 + 3 = 2², 1 + 3 + 5 = 3²", "30² = 900"], "30**2", ""),
]

INTERVIEW = [
 ("Introduce yourself.", "Name, course, strongest subject and one project with its result. End with what you want to learn. Keep it under 90 seconds.", [("Why did you choose this branch?", "Give one honest reason and one example.")]),
 ("Why TCS?", "Say what you really know: large projects in many fields, and training for new people. Connect it to something you want to learn. Do not only say that the company is big.", [("Where do you see yourself in five years?", "Name a skill and a role, not a salary.")]),
 ("Would you move to another city or work at night?", "Answer honestly. If yes, say it clearly. If there is a limit, say it now and give the reason in one sentence.", [("And if the project uses a language you do not know?", "Tell about a time when you learned something new quickly.")]),
 ("Explain your final-year project.", "The problem, who uses it, your part, the tools, the result. Then one difficulty and how you solved it.", [("What would you add if you had one more month?", "Name one useful thing and say why.")]),
 ("What are the four ideas of object-oriented programming? Give an example from daily life.", "Encapsulation: a cash machine hides its inside. Abstraction: you press a button and need not know how it works. Inheritance: a car is a vehicle. Polymorphism: “start” does something different for a car and for a phone.", [("Overloading or overriding: which one is decided at run time?", "Overriding.")]),
 ("What is the difference between DELETE, TRUNCATE and DROP?", "DELETE removes the rows that fit a WHERE. TRUNCATE empties the whole table. DROP removes the table itself.", [("Can you undo a DELETE?", "Yes, with ROLLBACK, as long as the transaction is still open.")]),
 ("What are the steps of the software development life cycle?", "Requirements, design, coding, testing, delivery, maintenance. Say in one sentence what happens in each step.", [("Where do most mistakes start?", "Often in the requirements, when a wish was not understood.")]),
 ("A team member does not do their part. What do you do?", "Talk to the person first and ask what is wrong. Offer help and agree on a date. Tell the leader only if nothing changes, and before the project is in danger.", []),
]

ABOUT = {
    "explanation": "Practice for the TCS test: numbers, English, reasoning, programming basics and interview questions. These are new questions of the kinds that the test pattern describes. They are not real test papers.",
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ("a × b = HCF × LCM", "For any two numbers a and b."), ("speed in km/h = speed in m/s × 3.6", "Useful for all train questions."),
        ("two discounts together = a + b − ab/100", "a and b in percent."), ("compound − simple interest for 2 years = P × (r/100)²", "P is the money at the start and r the interest in percent."),
    ]],
    "key_points": ["The time is short: a little more than one minute for each question.", "Most sources say that wrong answers do not cost marks. Check this in your test, and then do not leave anything empty.",
                   "Learn short ways for percent, time and work, trains, and remainders.", "In the coding part, read the input format twice and test special cases such as 0 and 1."],
}

# The subject of each question, in the same order. The letters are explained in question_sets.py.
AREAS = {"MCQ": "EEEERRRRRRPDQPPQ"}
