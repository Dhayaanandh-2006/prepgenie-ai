"""The Zoho practice set. New questions of the kinds that candidates report on the web. None is copied."""

MCQ = [
 ("easy", "In C, which value can stand after the word case in a switch?", "A constant such as 3 or 'a'", "The compiler must know the value before the program runs.",
  [("A variable", "Its value is only known when the program runs."), ("A text such as \"abc\"", "switch compares whole numbers and letters only."), ("A test such as x > 3", "case compares for equality only. Use if for a range.")]),
 ("medium", "Which SQL query gives the second highest salary, also when several people share the highest one?", "SELECT MAX(salary) FROM emp WHERE salary < (SELECT MAX(salary) FROM emp)", "The inner query finds the highest salary. The outer one takes the largest below it.",
  [("SELECT salary FROM emp ORDER BY salary DESC LIMIT 1 OFFSET 1", "If two people share the highest salary, this gives the highest salary again."), ("SELECT MAX(salary) - 1 FROM emp", "This only takes 1 away from the highest salary."), ("SELECT MIN(salary) FROM emp", "This is the lowest salary.")]),
 ("easy", "What does a foreign key do?", "It points to a row of another table and keeps the link correct", "The database refuses a value that does not exist in the other table.",
  [("It makes every query faster", "That is the work of an index."), ("It locks a table", "Locks come from transactions."), ("It must be different in every row", "That is true for a primary key.")]),
 ("medium", "A table stores order number, customer number and customer city. The city depends only on the customer number. Which normal form is broken?", "Third normal form", "The city depends on the key only through the customer number. That is a transitive dependency.",
  [("First normal form", "Every field holds a single value, so it is fine."), ("Second normal form", "The key is one column, so a field cannot depend on a part of it."), ("None", "The city should move to a customer table.")]),
 ("easy", "What is method overriding?", "A child class writes its own version of a method of the parent class", "Name and parameters stay the same. The object decides at run time which version is used.",
  [("Two methods with the same name but other parameters in one class", "That is overloading."), ("A method that calls itself", "That is recursion."), ("Hiding fields with private", "That is encapsulation.")]),
 ("medium", "What is true for an abstract class in Java, but not for an interface?", "It can have normal instance fields and a constructor", "An interface has only constants and no constructor.",
  [("You can create an object of it with new", "This works for neither of them."), ("A class can extend several of them", "A class extends only one class, but it can implement several interfaces."), ("It can have methods without a body", "Both can have them.")]),
 ("easy", "What is the difference between malloc and calloc?", "calloc sets the memory to 0, malloc leaves it as it is", "calloc also takes two values: the number of elements and their size.",
  [("malloc uses the stack", "Both use the heap."), ("calloc memory frees itself", "Both need free()."), ("malloc is only for numbers", "It gives plain bytes for any type.")]),
 ("easy", "Which data structure checks if brackets are balanced?", "Stack", "The bracket that was opened last must be closed first.",
  [("Queue", "It gives back the oldest bracket first."), ("Heap", "It sorts by size, not by time."), ("Graph", "There are no links to follow.")]),
 ("medium", "Which walk through a binary search tree gives the values in sorted order?", "Inorder", "Left part (smaller), then the node, then the right part (larger).",
  [("Preorder", "It starts with the root."), ("Postorder", "It ends with the root."), ("Level order", "It goes row by row.")]),
 ("medium", "What does virtual memory do?", "Each program gets its own address space, and parts of it can be on the disk", "The system loads a page into the RAM when the program needs it.",
  [("It makes the processor faster", "Moving pages to the disk even costs time."), ("It is the memory of the graphics card", "That is video memory."), ("It saves files in the cloud", "It has nothing to do with the internet.")]),
 ("medium", "How do you find the middle of a linked list in one walk?", "One pointer moves one step, a second one moves two steps", "When the fast pointer is at the end, the slow one is in the middle.",
  [("Count all nodes, then walk again to the half", "It works, but needs two walks."), ("Go to position n / 2 directly", "A linked list has no direct access."), ("Sort the list first", "Sorting changes the order and takes longer.")]),
 ("easy", "Which join keeps all rows of the left table, even without a partner?", "LEFT JOIN", "Missing values of the right table become NULL.",
  [("INNER JOIN", "It drops rows without a partner."), ("CROSS JOIN", "It combines every row with every row."), ("RIGHT JOIN", "It keeps all rows of the right table.")]),
]

OUTPUT = [
 ("easy", "for (int i = 1; i <= 3; i++) {\n    for (int j = 1; j <= i; j++)\n        printf(\"%d\", i * j);\n    printf(\" \");\n}", "1 24 369", "Row i prints i × 1 up to i × i. The space comes after each row.", [("i = 1", "1", ""), ("i = 2", "2 4", "without a space between them"), ("i = 3", "3 6 9", "")]),
 ("medium", "int x = 5;\nint size = sizeof(x++);\nprintf(\"%d %d\", size, x);", "4 5", "sizeof only looks at the type. It does not run x++, so x stays 5.", [("sizeof(x++)", "4", "an int has 4 bytes here"), ("x", "5", "x++ never ran")]),
 ("medium", "int f(int n) {\n    return n < 2 ? n : f(n - 1) + f(n - 2);\n}\n---\nprintf(\"%d\", f(7));", "13", "These are the Fibonacci numbers: 0 1 1 2 3 5 8 13.", [("f(2)", "1", ""), ("f(5)", "5", ""), ("f(6)", "8", ""), ("f(7)", "13", "8 + 5")]),
 ("hard", "void show(int n) {\n    if (n == 0) return;\n    printf(\"%d \", n);\n    show(n - 1);\n    printf(\"%d \", n);\n}\n---\nshow(3);", "3 2 1 1 2 3", "The first print runs on the way down. The second print waits until the inner call is finished, so it runs on the way back.", [("on the way down", "3 2 1", ""), ("on the way back", "1 2 3", "")]),
 ("easy", "int a = 7, b = 2;\nfloat c = a / b;\nprintf(\"%.1f %.1f\", c, (float)a / b);", "3.0 3.5", "a / b divides two whole numbers, so the .5 is lost before it is saved. (float)a changes the type first.", [("a / b", "3", "whole number"), ("(float)a / b", "3.5", "")]),
 ("medium", "int n = 2;\nswitch (n) {\n    case 1: printf(\"A\");\n    case 2: printf(\"B\");\n    case 3: printf(\"C\"); break;\n    default: printf(\"D\");\n}", "BC", "The switch jumps to case 2. There is no break, so it goes on into case 3.", [("case 2", "B", "no break"), ("case 3", "C", "break ends it")]),
 ("medium", "int next() {\n    static int n = 10;\n    return n += 5;\n}\n---\nnext();\nnext();\nprintf(\"%d\", next());", "25", "A static variable is set to 10 only once and keeps its value between the calls.", [("first call", "15", ""), ("second call", "20", ""), ("third call", "25", "")]),
 ("hard", "int a[] = {10, 20, 30, 40};\nint *p = a;\nprintf(\"%d \", *p++);\nprintf(\"%d \", ++*p);\nprintf(\"%d\", *(p + 1));", "10 21 30", "*p++ gives the value and then moves the pointer. ++*p adds 1 to the value and does not move the pointer.", [("*p++", "10", "p now points to 20"), ("++*p", "21", "a[1] becomes 21"), ("*(p + 1)", "30", "")]),
 ("easy", "char c = 'A';\nc += 4;\nprintf(\"%c %d\", c, c - 'A');", "E 4", "A letter is a number in C. Four letters after A comes E.", [("c += 4", "E", "65 + 4 = 69")]),
 ("medium", "int i = 0, a = 0, b = 5;\nif (a && ++b) i = 1;\nif (b || ++a) i += 2;\nprintf(\"%d %d %d\", i, a, b);", "2 0 5", "&& stops when the left side is false. || stops when the left side is true. So neither ++ runs.", [("a && ++b", "false", "++b is skipped"), ("b || ++a", "true", "++a is skipped"), ("i += 2", "2", "")]),
 ("medium", "void swap(int x, int y) {\n    int t = x;\n    x = y;\n    y = t;\n}\n---\nint a = 3, b = 8;\nswap(a, b);\nprintf(\"%d %d\", a, b);", "3 8", "C gives copies to a function. Only the copies are swapped. Pointers would change a and b.", [("swap(a, b)", "x = 8, y = 3", "only copies"), ("a, b", "3 8", "not changed")]),
 ("hard", "unsigned int u = 1;\nint s = -2;\nprintf(\"%s\", u + s > 0 ? \"positive\" : \"negative\");", "positive", "When int and unsigned int meet, both become unsigned. −1 turns into 4294967295.", [("u + s", "4294967295", "unsigned")]),
 ("easy", "int n = 1234, r = 0;\nwhile (n) {\n    r = r * 10 + n % 10;\n    n /= 10;\n}\nprintf(\"%d\", r);", "4321", "Each round takes the last digit of n and puts it at the end of r.", [("round 1", "r = 4, n = 123", ""), ("round 2", "r = 43, n = 12", ""), ("round 3", "r = 432, n = 1", ""), ("round 4", "r = 4321, n = 0", "ends")]),
 ("medium", "int x = 12;\nprintf(\"%d %d %d\", x & 10, x | 3, x << 1);", "8 15 24", "12 is 1100. & keeps common bits, | joins bits, << 1 doubles the number.", [("1100 & 1010", "1000 = 8", ""), ("1100 | 0011", "1111 = 15", ""), ("1100 << 1", "11000 = 24", "")]),
 ("medium", "char s[] = \"compiler\";\ns[4] = '\\0';\nprintf(\"%s %d\", s, (int)sizeof(s));", "comp 9", "%s stops at the first '\\0'. The array still has 8 letters and the old '\\0', so 9 bytes.", [("s[4] = '\\0'", "comp", "the text ends here"), ("sizeof(s)", "9", "size of the array")]),
]

NUMBERS = [
 ("easy", "Two travellers start 300 km apart and drive towards each other at 35 km/h and 40 km/h. After how many hours do they meet?", "time = distance / (v₁ + v₂)", {"v₁, v₂": "speeds in km/h"}, ["Together they close 35 + 40 = 75 km each hour", "300 / 75 = 4 hours"], "300 / (35 + 40)", "h"),
 ("easy", "A trader buys a scooter for ₹24000, repairs it for ₹3000 and sells it for ₹31050. What is the profit in percent?", "profit % = (selling price − cost) / cost × 100", {"cost": "price plus repair"}, ["Cost = 24000 + 3000 = 27000", "Profit = 31050 − 27000 = 4050", "4050 / 27000 × 100 = 15%"], "(31050 - 27000) / 27000 * 100", "%"),
 ("medium", "Two cards are taken from a pack of 52, one after the other, without putting the first one back. What is the chance in percent that both are hearts?", "P = 13/52 × 12/51", {"P": "probability"}, ["First heart: 13 of 52", "Second heart: 12 of 51", "Product = 1/17 = 5.88%"], "13 / 52 * 12 / 51 * 100", "%"),
 ("medium", "A needs 12 days for a job and B needs 18 days. They work together for 4 days, then A leaves. How many more days does B need?", "rest = 1 − 4 × (1/12 + 1/18)", {"rest": "part of the job that is left"}, ["Together they do 5/36 per day", "After 4 days 20/36 is done and 16/36 is left", "B needs 16/36 × 18 = 8 days"], "(1 - 4 * (1/12 + 1/18)) * 18", "days"),
 ("easy", "The average of 8 numbers is 25. After one number is removed, the average of the others is 23. Which number was removed?", "removed = 8 × 25 − 7 × 23", {}, ["Sum of all: 200", "Sum of the other 7: 161", "200 − 161 = 39"], "8 * 25 - 7 * 23", ""),
 ("medium", "The price of sugar goes up by 25%. By how many percent must a family use less, so that it spends the same amount?", "less % = rise / (100 + rise) × 100", {"rise": "25"}, ["New price = 1.25 × old price", "New amount = 1/1.25 = 0.8 of the old amount", "20% less"], "25 / 125 * 100", "%"),
 ("medium", "40 litres of salt water contain 10% salt. How many litres of water must evaporate, so that it contains 16% salt?", "salt stays the same: 0.10 × 40 = 0.16 × V", {"V": "litres that are left"}, ["Salt = 4", "V = 4 / 0.16 = 25 litres", "40 − 25 = 15 litres"], "40 - 0.10 * 40 / 0.16", "litres"),
 ("medium", "A father is 4 times as old as his son. In 10 years he will be 2.5 times as old. How old is the son now?", "4s + 10 = 2.5 × (s + 10)", {"s": "age of the son now"}, ["4s + 10 = 2.5s + 25", "1.5s = 15", "s = 10"], "(2.5 * 10 - 10) / (4 - 2.5)", "years"),
 ("hard", "How many zeros stand at the end of 130! ?", "zeros = 130//5 + 130//25 + 130//125", {"//": "division without the rest"}, ["Each 5 with a 2 gives one zero, and there are enough 2s", "26 + 5 + 1 = 32"], "130 // 5 + 130 // 25 + 130 // 125", ""),
 ("easy", "What comes next: 3, 8, 15, 24, 35, … ?", "term n = (n + 1)² − 1", {"n": "position"}, ["4 − 1, 9 − 1, 16 − 1, 25 − 1, 36 − 1", "Next: 49 − 1 = 48"], "7**2 - 1", ""),
 ("medium", "What is the angle between the hands of a clock at 4:20, in degrees?", "angle = |30h − 5.5m|", {"h": "hours", "m": "minutes"}, ["30 × 4 = 120", "5.5 × 20 = 110", "Difference = 10"], "abs(30 * 4 - 5.5 * 20)", "°"),
 ("medium", "In how many different ways can the letters of LEVEL be arranged?", "n! / (2! × 2!)", {"n": "number of letters"}, ["5! = 120", "L and E come twice each, so divide by 2 × 2", "120 / 4 = 30"], "factorial(5) / (2 * 2)", ""),
]

INTERVIEW = [
 ("Introduce yourself.", "Name, course and strongest language. Then one project: the problem, your part and the result. Keep it under 90 seconds.", [("Which part did you write alone?", "Name one clear part and one decision that you made.")]),
 ("Why Zoho, and not another company?", "Name one Zoho product that you tried yourself and one thing you noticed in it. Then connect the product work to what you like to build.", [("What would you improve in that product?", "Name one small, concrete change and who it helps.")]),
 ("Write a query for the second highest salary. What changes for the N-th highest?", "SELECT MAX(salary) FROM emp WHERE salary < (SELECT MAX(salary) FROM emp). For N, use DENSE_RANK() OVER (ORDER BY salary DESC) and take the rows with rank N.", [("Why DENSE_RANK and not ROW_NUMBER?", "Equal salaries must get the same rank.")]),
 ("Reverse a linked list.", "Keep three pointers: previous, current and next. Save next, turn the link of current around to previous, then move all one step. It takes O(n) time and O(1) memory.", [("What about an empty list or one node?", "The loop does not harm them. Say that you checked it.")]),
 ("What is the difference between static and dynamic memory?", "Static memory has a size that is known before the program runs. Dynamic memory comes from the heap while it runs, with malloc, and must be given back with free.", [("What is a memory leak?", "Memory that is no longer used, but was never given back.")]),
 ("Design a program that books train or bus tickets.", "Start with the data: train, coach, seat, passenger, ticket. Then the functions: check free seats, book, cancel, waiting list, print the chart. Write one function for each. Say what happens when the train is full and when a seat gets free.", [("A person travels only a part of the way. Can you sell the seat again?", "Save the booked stations for each seat. A seat is free if the parts do not overlap.")]),
 ("How can you prevent a deadlock?", "Break one of the four conditions. The simplest way: every thread takes the locks in the same order. Another way is a time limit when it waits for a lock.", [("Which four conditions?", "Mutual exclusion, hold and wait, no preemption, circular wait.")]),
 ("How would you make your solution from the coding round faster?", "First say the time it takes now, for example O(n²). Find the repeated work, for example a search in a loop. Replace it, for example with a hash table or by sorting first. Then say the new time.", [("What does it cost?", "Usually more memory. Say how much.")]),
 ("What was the hardest problem in your project?", "Describe the problem, two ideas that you tried, what worked, and what you would do differently today.", []),
]

ABOUT = {
    "explanation": "Practice for the Zoho drive: C programs, aptitude, databases and object-oriented programming. These are new questions of the kinds that candidates report. They are not real test papers.",
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ("profit % = (selling price − cost) / cost × 100", "The cost includes repairs."),
        ("time to meet = distance / (v₁ + v₂)", "Two people move towards each other."),
        ("work per day = 1/a + 1/b", "a and b are the days that each person needs alone."),
        ("angle = |30h − 5.5m|", "The angle between the hands of a clock. If it is above 180, take 360 − angle."),
    ]],
    "key_points": ["Trace C programs on paper: write down every variable after each line.", "Learn sizeof, static, pointers, recursion, switch without break, and && and || very well.",
                   "Solve arrays, strings, matrices and patterns without ready-made library functions.", "For the long round, plan the functions first and then write a booking program from zero."],
}

# The subject of each question, in the same order. The letters are explained in question_sets.py.
AREAS = {"MCQ": "PQQQPPPDDSDQ", "NUMBERS": "NNNNNNNNNRNN"}
