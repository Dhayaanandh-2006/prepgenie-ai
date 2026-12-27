r"""Question types that candidates and websites report from earlier years. The questions themselves are new, never copied.

QUESTIONS: ## company, then lines: level | letter of the subject | question | right | wrong | wrong | wrong | reason
REPORTS: {company: [(years, what came up, title of the source, address)]}, shown on the Companies page.
"""

QUESTIONS = r"""
## tcs
medium | N | Which digit must stand at the star, so that 47*6 can be divided by 9? | 1 | 2 | 8 | 7 | The sum of the digits must be a multiple of 9: 4 + 7 + 6 = 17, and 17 + 1 = 18.
medium | N | How many factors does 360 have? | 24 | 18 | 12 | 36 | 360 = 2³ × 3² × 5, so (3 + 1) × (2 + 1) × (1 + 1) = 24.
hard | N | What is the smallest three-digit number that leaves the rest 3 when it is divided by 5, by 6 and by 8? | 123 | 243 | 103 | 120 | The LCM of 5, 6 and 8 is 120, and 120 + 3 = 123.
hard | N | What is the last digit of 2⁵⁵ × 3¹⁰? | 2 | 4 | 8 | 6 | 2⁵⁵ ends with 8 (55 = 4 × 13 + 3) and 3¹⁰ ends with 9. 8 × 9 = 72.
medium | R | 15 August 1947 was a Friday. What day was 15 August 1948? | Sunday | Saturday | Friday | Monday | 1948 was a leap year, and 29 February lies in between. So the day moves by 2.
## infosys
hard | R | Every letter stands for one digit: SO + SO = TOO. Which digit is S? | 5 | 1 | 0 | 6 | 50 + 50 = 100. So T = 1, O = 0 and S = 5.
medium | R | Every letter stands for one digit: 3A + B7 = 82. What is A + B? | 9 | 8 | 10 | 11 | A + 7 ends with 2, so A = 5 and 1 is carried. 3 + B + 1 = 8, so B = 4.
hard | R | n is a whole number. Is n even? (1) 3n is even. (2) n + 4 is even. What do you need? | Each statement alone is enough | Only both together are enough | Only statement 1 is enough | Even both are not enough | 3 and 4 do not change the question: 3n is even only if n is, and the same is true for n + 4.
hard | R | Two ropes burn for 60 minutes each, but not evenly. How do you measure 45 minutes? | Light one rope at both ends and the other at one end. When the first is gone, light the second at its other end | Light both ropes at one end and stop at three quarters | Light one rope in the middle | Cut one rope into four parts | The first rope needs 30 minutes. The rest of the second one then burns from both ends in 15 minutes.
hard | R | Four people need 1, 2, 5 and 10 minutes to cross a dark bridge. Only two can walk at the same time, and they have one lamp. What is the shortest total time? | 17 minutes | 19 minutes | 18 minutes | 20 minutes | 1 and 2 go (2), 1 returns (1), 5 and 10 go (10), 2 returns (2), 1 and 2 go (2): 17.
medium | P | Pseudo code: x = 5. For i = 1 to 3: x = x + i; if x is even, x = x / 2. What is x at the end? | 4 | 8 | 11 | 5 | i = 1: 6, then 3. i = 2: 5. i = 3: 8, then 4.
## wipro
medium | N | The ages of A and B add up to 50. Five years ago A was 3 times as old as B. How old is A now? | 35 | 40 | 30 | 38 | Five years ago the sum was 40, so 30 and 10. Now 35 and 15.
medium | N | Which smallest number must be added to 1056, so that 23 divides the sum? | 2 | 3 | 21 | 1 | 1056 = 23 × 45 + 21, so 2 are missing.
medium | R | T sits at the left end and R at the right end of five seats. P sits directly left of Q, and S sits between Q and R. Who sits in the middle? | Q | P | S | T | The order is T P Q S R.
medium | E | Which sentence is the best start for an essay with the title “AI in education”? | AI can help students learn at their own speed, but it cannot replace a good teacher. | In this essay I will write about AI in education because it is the title. | AI is good and also bad and there are many things. | Hello, my name is Ravi and I like AI. | It says the topic and an opinion in one clear sentence.
medium | D | What is a fast and simple way to check if two words are anagrams? | Count each letter in both words and compare | Compare the first and the last letter | Reverse one word | Compare only the lengths | The same letters must appear equally often. Counting needs O(n).
## accenture
medium | P | Pseudo code: a = 12; a = a >> 2; a = a + 5; print a. What is printed? | 8 | 11 | 17 | 53 | Moving by 2 places to the right divides by 4: 3. Then 3 + 5 = 8.
medium | P | Pseudo code: a = 6, b = 3; print (a & b) + (a|b). What is printed? | 9 | 7 | 18 | 5 | 110 & 011 = 010 (2), 110|011 = 111 (7). 2 + 7 = 9.
easy | P | What does the spreadsheet formula =COUNTIF(A1:A10, ">50") give? | How many of these cells are larger than 50 | The sum of the cells larger than 50 | The first cell larger than 50 | The average of the cells | SUMIF would add them up.
medium | P | What do the $ signs in the spreadsheet cell $A$1 mean? | The cell stays the same when the formula is copied | The value is money | The cell is locked with a password | The cell is hidden | Without $ the letter and the number move with the copy.
medium | W | A company rents virtual machines and installs everything on them itself. Which cloud model is this? | IaaS | SaaS | PaaS | DaaS | Infrastructure as a service: only the machines are rented.
medium | W | A shop gets more servers automatically during a sale and fewer after it. What is this called? | Elasticity | Encryption | Migration | Latency | The cloud grows and shrinks with the need.
medium | W | What is the difference between symmetric and asymmetric encryption? | One shared key, or a pair of a public and a private key | One is for text, the other for pictures | One works only offline | One is legal, the other is not | HTTPS uses the key pair to agree on one shared key.
## cognizant
medium | Q | Which query gives the employees who earn more than the average? | SELECT name FROM emp WHERE salary > (SELECT AVG(salary) FROM emp) | SELECT name FROM emp WHERE salary > AVG(salary) | SELECT name FROM emp GROUP BY AVG(salary) | SELECT AVG(name) FROM emp WHERE salary | AVG cannot stand directly in WHERE. The inner query calculates it first.
medium | Q | How do you find mail addresses that appear more than once? | GROUP BY email HAVING COUNT(*) > 1 | WHERE COUNT(email) > 1 | ORDER BY email LIMIT 1 | SELECT DISTINCT email | The groups are counted, and HAVING keeps those with more than one row.
hard | D | Every number of a list appears twice, only one appears once. How do you find it without extra memory? | XOR all numbers | Add all numbers | Multiply all numbers | Take the middle number | Two equal numbers give 0 with XOR, so only the single one is left.
medium | N | A chair is sold for ₹640 with a loss of 20%. At which price is the profit 10%? | ₹880 | ₹704 | ₹832 | ₹800 | The cost is 640 / 0.8 = 800, and 800 × 1.1 = 880.
medium | N | A wire forms a square with a side of 22 cm. It is bent into a circle. What is the radius? (π = 22/7) | 14 cm | 7 cm | 22 cm | 28 cm | The length is 88 cm, and 2 × 22/7 × r = 88 gives r = 14.
## capgemini
medium | R | In a 4 × 4 grid each row and each column has circle, square, star and cross once. The first row begins with circle and ends with cross. The second column already has a star below. What stands second in the first row? | Square | Star | Circle | Cross | Square and star are left for this row, and the star is already used in the column.
medium | R | ? × ? − ? = 20, and the three digits are different. Which digits fit in this order? | 3, 8, 4 | 5, 4, 1 | 6, 3, 2 | 7, 3, 2 | 3 × 8 − 4 = 20. The others give 19, 16 and 19.
medium | R | A switch with the code 3142 puts the third sign first, then the first, the fourth and the second one. What comes out for A B C D? | C A D B | B D A C | C D A B | D B C A | Third C, first A, fourth D, second B.
hard | P | Pseudo code: f(n) returns 0 if n is 0, else n mod 2 + f(n / 2) with whole numbers. What is f(13)? | 3 | 4 | 6 | 1 | It counts the ones in binary: 13 = 1101.
medium | P | Pseudo code: count = 0. For i = 1 to 4, for j = i to 4: count = count + 1. What is count? | 10 | 16 | 12 | 8 | 4 + 3 + 2 + 1 = 10.
medium | P | Pseudo code: x = 10; if (x & (x − 1)) == 0 print "A", else print "B". What is printed? | B | A | AB | Nothing | 1010 & 1001 = 1000, which is not 0. 10 is not a power of two.
## zoho
hard | P | int a[5] begins at the address 1000, and an int has 4 bytes. What are a + 1 and &a + 1? | 1004 and 1020 | 1004 and 1004 | 1001 and 1005 | 1020 and 1004 | a + 1 moves by one int. &a + 1 moves by the whole array of 20 bytes.
medium | P | What does printf("%d", 5 > 3 > 1) print in C? | 0 | 1 | 5 | An error | 5 > 3 gives 1, and 1 > 1 is false.
hard | P | An int has 4 bytes. What is sizeof('a') in C? | 4 | 1 | 2 | 8 | In C a letter in single quotes is an int. In C++ it would be 1.
medium | N | A car drives half of the way at 40 km/h and the other half at 60 km/h. What is the average speed? | 48 km/h | 50 km/h | 45 km/h | 52 km/h | 2 × 40 × 60 / (40 + 60) = 48.
## amazon
hard | D | You want the largest group of numbers in which any two differ by at least d. What is the plan? | Sort, then always take the next number that is far enough from the last one | Take the largest numbers first without sorting | Try all groups | Put all numbers into a stack | After sorting only the last taken number must be compared.
medium | D | Find the mistake: sum = 0; for (i = 0; i <= n; i++) sum += a[i]; the array a has n items. | The loop goes one step too far | sum must start with 1 | i must start with 1 | sum += is not allowed | The last index is n − 1, so the test must be i < n.
hard | D | You want to attend as many meetings as possible. Each has a start and an end. Which one do you choose first? | The one that ends first | The shortest one | The one that starts first | The longest one | It leaves the most time for the others.
medium | R | Work situation: tomorrow is a deadline, and a mistake stops some customers from paying. What is best? | Tell the team at once, repair the payment first and say what will be late | Finish the task and report the mistake later | Wait until a customer complains | Repair it alone at night and tell nobody | Customers come first, and everybody can plan if they know early.
"""

REPORTS = {
    "tcs": [("2023–2025", "The questions change, but the types return: number system, percent, time and work, series, and programs with arrays, strings and sorting. TCS does not publish old papers.", "TCS previous year questions, Unstop", "https://unstop.com/blog/tcs-nqt-previous-year-question-papers"),
            ("2025", "Coding with one easier program (35 minutes) and one medium program (55 minutes).", "TCS 2025 analysis, onlinestudy4u", "https://onlinestudy4u.in/?p=4975")],
    "infosys": [("2024", "15 reasoning, 10 number, 20 English, 5 pseudo code and 4 puzzle questions.", "Infosys papers, PrepInsta", "https://prepinsta.com/infosys/"),
                ("Older years", "Sums with letters instead of digits. The websites do not agree if they are still asked.", "Sums with letters, Unstop", "https://unstop.com/blog/infosys-cryptarithmetic-questions/amp")],
    "wipro": [("2020–2024", "HCF and LCM, ages, percent, profit, speed, seating, blood relations and coding of words. Programs with strings and arrays. An essay, for example about AI in education.", "Wipro previous papers, Unstop", "https://unstop.com/blog/wipro-previous-year-paper"),
              ("2022", "Report of a candidate.", "Wipro interview experience 2022, GeeksforGeeks", "https://www.geeksforgeeks.org/?p=720390")],
    "accenture": [("2021–2022", "A program about food for rats in houses was reported several times. In 2025 a similar one was reported.", "Accenture coding questions, PrepInsta", "https://prepinsta.com/accenture/coding/"),
                  ("2023–2024", "Pseudo code in which numbers are moved by bits or changed in loops.", "Accenture pseudo code, Talent Battle", "https://talentbattle.in/accenture/pseudocode")],
    "cognizant": [("February 2025", "Two programs and two SQL questions in one hour, for example the single number of a list and counting letters.", "Interview experience 2025, Naukri Code 360", "https://www.naukri.com/code360/interview-experiences/cognizant-technology-pvt-ltd/cognizant-interview-experience-on-campus-feb-2025"),
                  ("Other years", "Profit and loss, area and volume, blood relations, and queries about departments and salaries.", "Cognizant papers, PrepInsta", "https://prepinsta.com/cognizant/")],
    "capgemini": [("2021–2022", "Pseudo code with bit operators, if, loops, switch and recursion, about 25 to 30 questions in 30 minutes.", "Interview experience, GeeksforGeeks", "https://www.geeksforgeeks.org/?p=992376"),
                  ("Since 2021", "4 games from a list of 24: grid, digit, switch, motion and rule games.", "Capgemini games, PrepInsta", "https://prepinsta.com/capgemini-game-based-aptitude-test/")],
    "zoho": [("2021", "10 aptitude and 10 C output questions, in another drive 20 C output and 10 aptitude questions. Mostly pointers, arrays, loops and static variables.", "First round 2021, LeetCode", "https://leetcode.com/discuss/interview-question/1264983/zoho-sde-intern-round-1-questions/"),
             ("August 2024", "Aptitude and easy C first, harder C in round 2, and building an application in round 3.", "Zoho experience 2024, Interview Query", "https://www.interviewquery.com/guides/zoho-software-engineer/experiences/26156")],
    "amazon": [("2020", "Finding mistakes (20 minutes), coding (70), work style (20) and reasoning (35).", "Interview experience 2020, Naukri Code 360", "https://www.naukri.com/code360/interview-experiences/amazon/amazon-interview-experience-by-sanjana-on-campus-sep-2020-97"),
               ("2025", "Two online tests and one interview. One problem asked for the largest group with a smallest difference.", "Internship experience, LeetCode", "https://leetcode.com/discuss/interview-experience/5931693/Amazon-SDE-6m-Internship-Interview-Experience/")],
}
