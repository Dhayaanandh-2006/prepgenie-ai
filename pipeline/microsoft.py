"""The Microsoft practice set. New questions of the kinds that candidates report on the web. None is copied."""

MCQ = [
 ("medium", "How fast can you check if a binary tree with n nodes is balanced?", "O(n)", "Each call returns the height, and a special value if a part is not balanced. So each node is visited once.",
  [("O(log n)", "You must look at every node."), ("O(n²) is the best", "This happens when the height is calculated again for each node."), ("O(1)", "One look at the root is not enough.")]),
 ("medium", "A list has only the values 0, 1 and 2. How do you sort it in one walk without extra memory?", "Three pointers: for the 0s, the 2s and the current place", "0s are swapped to the left part and 2s to the right part.",
  [("Merge sort", "It needs O(n log n) and extra memory."), ("Two walks: count, then write", "It works, but needs a second walk."), ("Binary search", "The list is not sorted.")]),
 ("medium", "One value fills more than half of a list. How do you find it in O(n) with O(1) memory?", "Keep one candidate and a counter (Boyer-Moore vote)", "Equal values count up, others count down. At 0 a new candidate starts. The value with more than half survives.",
  [("Count all values in a hash map", "It needs O(n) memory."), ("Take the largest value", "The largest value can come only once."), ("Take the first value", "It can be any value.")]),
 ("easy", "What do two threads of the same process share?", "The heap and the global variables", "Each thread has only its own stack and its own registers.",
  [("The stack", "Each thread has its own."), ("The registers", "Each thread has its own."), ("Nothing", "That is true for separate processes.")]),
 ("medium", "Which HTTP request gives the same end result when it is sent twice, and replaces a whole entry?", "PUT", "It writes the same entry again.",
  [("POST", "It usually makes a second entry."), ("CONNECT", "It opens a tunnel."), ("OPTIONS", "It only asks what is allowed.")]),
 ("medium", "Why does a database index make a search fast, and what does it cost?", "It is a sorted tree; each write takes longer", "A search needs only a few steps, but every new row must also go into the tree.",
  [("It keeps the whole table in the RAM; nothing", "An index is a structure of its own, and it is not free."), ("It makes rows smaller; reading", "The rows do not change."), ("It removes equal rows; memory", "Only a unique index refuses equal values.")]),
 ("medium", "What is the difference between a mutex and a counting semaphore?", "A mutex lets one thread in, a semaphore lets up to N in", "The thread that locks a mutex also unlocks it.",
  [("They are the same", "Only a semaphore with N = 1 is similar."), ("A mutex is only for processes", "Both exist for threads and processes."), ("A semaphore cannot block", "It blocks when the counter is 0.")]),
 ("easy", "A video call loses a small packet. Why does it often use UDP?", "A late picture is useless, so speed counts more than a complete stream", "UDP does not wait and does not send again.",
  [("UDP repairs lost packets", "TCP does this."), ("UDP is safer", "It has no encryption of its own."), ("TCP cannot send videos", "It can. Films often use it.")]),
 ("medium", "When does quick sort need O(n²)?", "When the pivot is always the smallest or largest value", "Then one part is empty and the other one has only one value less.",
  [("When the pivot is always the middle value", "This is the best case: O(n log n)."), ("Never", "Only the average is O(n log n)."), ("When the list has an even length", "The length does not matter.")]),
 ("hard", "How many parts of a list (numbers next to each other) have the sum K? Negative numbers are allowed. What gives O(n)?", "Sums from the start, and a hash map that counts them", "A part has the sum K if an earlier sum is exactly K smaller than the current one.",
  [("A sliding window", "With negative numbers you do not know which end to move."), ("Sort first", "Sorting destroys the neighbours."), ("Two loops", "They need O(n²).")]),
 ("easy", "Which data goes on the heap in C++?", "Objects that are made with new", "They live until delete, also after the function ends.",
  [("Local variables", "They are on the stack."), ("Function calls", "They use the stack."), ("The program code", "It has its own area.")]),
 ("medium", "Why does a parent class in C++ need a virtual destructor?", "So that deleting through a parent pointer also cleans up the child part", "Without it, the behaviour is undefined, and often the child's destructor does not run.",
  [("So that the program starts faster", "It even needs one more step."), ("So that the class cannot be copied", "This has nothing to do with it."), ("The compiler demands it for every class", "It is only needed when objects are deleted through a parent pointer.")]),
 ("easy", "When does dynamic programming help?", "When the same smaller problems come again and again", "Each one is solved once and saved.",
  [("When all smaller problems are different", "Then saving has no use."), ("Only for sorting", "It is used for many other problems."), ("When there is no smaller problem", "It needs smaller problems.")]),
 ("medium", "More and more people use a website. What is horizontal scaling?", "More servers behind a load balancer", "The requests are shared between the servers.",
  [("One stronger server", "This is vertical scaling."), ("A wider web page", "This is only the design."), ("Fewer functions", "This may help, but it is not scaling.")]),
]

OUTPUT = [
 ("easy", "a = [1, 2, 3]\nb = a\nc = a[:]\nb.append(4)\nprint(len(a), len(c))", "4 3", "b is only a second name for the same list. a[:] makes a copy.", [("b = a", "same list", ""), ("c = a[:]", "new list", ""), ("b.append(4)", "a has 4 values, c has 3", "")], "Python"),
 ("hard", "f = [lambda: i for i in range(3)]\nprint(f[0](), f[2]())", "2 2", "The functions do not save the value of i. They look at i when they are called, and then it is 2.", [("after the loop", "i = 2", ""), ("f[0]()", "2", "not 0")], "Python"),
 ("hard", "nums, k = [1, 2, 3, -3, 3], 3\nseen, total, count = {0: 1}, 0, 0\nfor x in nums:\n    total += x\n    count += seen.get(total - k, 0)\n    seen[total] = seen.get(total, 0) + 1\nprint(count)", "5", "It counts the parts with the sum 3: 1+2, 3, 1+2+3−3, 3−3+3 and the last 3.", [("total = 3", "count = 1", ""), ("total = 6", "count = 2", ""), ("total = 3", "count = 3", ""), ("total = 6", "count = 5", "3 was seen twice")], "Python"),
 ("medium", "int x = 5;\nint *p = &x;\nint **q = &p;\n**q = 9;\nprintf(\"%d %d\", x, *p);", "9 9", "q points to p, and p points to x. So **q is x itself.", [("*q", "p", ""), ("**q = 9", "x = 9", "")]),
 ("medium", "struct Point { int x; };\nstruct Point a = {1}, b = a;\nb.x = 7;\nprintf(\"%d %d\", a.x, b.x);", "1 7", "b = a copies the whole struct. Later changes to b do not touch a.", [("b = a", "b.x = 1", "a copy"), ("b.x = 7", "a.x is still 1", "")]),
 ("medium", "int n = 29, count = 0;\nwhile (n) {\n    n &= n - 1;\n    count++;\n}\nprintf(\"%d\", count);", "4", "n & (n − 1) removes the last 1 of the binary number. 29 is 11101 and has four of them.", [("11101", "11100", "count = 1"), ("11100", "11000", "count = 2"), ("11000", "10000", "count = 3"), ("10000", "0", "count = 4")]),
]

NUMBERS = [
 ("medium", "A network has the size /27. How many addresses can devices use?", "devices = 2^(32 − 27) − 2", {"2": "the network address and the broadcast address"}, ["32 − 27 = 5 bits are left", "2⁵ = 32", "32 − 2 = 30"], "2**(32 - 27) - 2", ""),
 ("medium", "100 closed doors stand in a row. Person 1 changes every door, person 2 every second door, person 3 every third door, and so on up to person 100. How many doors are open at the end?", "open doors = number of squares up to 100", {}, ["Door n is changed once for each divisor of n", "Only squares have an odd number of divisors", "1, 4, 9 … 100: 10 doors"], "sqrt(100)", ""),
 ("medium", "How many times do the two hands of a clock lie exactly on each other in 24 hours?", "times = 24 / (12/11)", {"12/11": "hours between two meetings"}, ["In 12 hours the minute hand passes the hour hand 11 times", "In 24 hours: 22"], "24 / (12 / 11)", ""),
 ("easy", "A service gets 96000 requests per minute. One server can answer 200 requests per second. How many servers are needed at least?", "servers = requests per second / 200", {}, ["96000 / 60 = 1600 per second", "1600 / 200 = 8"], "96000 / 60 / 200", ""),
 ("easy", "2 million users save one picture of 50 KB each. How many GB is this? (1 GB = 1 000 000 KB)", "size = users × KB / 1 000 000", {}, ["2 000 000 × 50 = 100 000 000 KB", "= 100 GB"], "2000000 * 50 / 1000000", "GB"),
 ("hard", "How many different binary search trees can hold the numbers 1, 2, 3 and 4?", "trees = C(2n, n) / (n + 1)", {"n": "how many numbers"}, ["This is the Catalan number for n = 4", "C(8, 4) = 70", "70 / 5 = 14"], "comb(8, 4) / 5", ""),
 ("easy", "Three fair coins are thrown. What is the chance in percent of at least two heads?", "P = good cases / 8", {}, ["HHT, HTH, THH, HHH: 4 cases", "4 / 8 = 50%"], "4 / 8 * 100", "%"),
]

INTERVIEW = [
 ("Introduce yourself.", "Name, course and what you like to build. Then one project: the problem, your part, the result. Keep it under 90 seconds.", [("What are you most proud of in it?", "Name one decision and what it changed.")]),
 ("Why Microsoft?", "Name a product you use and one technical thing about it that interests you. Connect it to your own work.", [("What would you change in this product?", "One concrete idea, who it helps, and how you would test it.")]),
 ("Tell me about feedback that was hard to hear. (Growth mindset)", "What was said, what you thought first, what you changed, and what became better. Do not defend yourself.", [("How do you ask for feedback today?", "Name a habit, for example a short talk after each project part.")]),
 ("How do you find a circle in a linked list, and where does it start?", "A slow and a fast pointer meet inside the circle. Then put one pointer back to the start. Both now go one step at a time and meet at the first node of the circle.", [("How much memory does it need?", "O(1), only two pointers.")]),
 ("How do you check if a binary tree is a search tree?", "Give every node an allowed range. Going left sets the upper limit, going right the lower limit. It is not enough to compare a node with its two children.", [("Do you know a second way?", "Walk inorder. Each value must be larger than the one before.")]),
 ("Design a parking garage.", "Ask first: how many levels, which vehicles, how do people pay? Then classes: Garage, Level, Spot, Vehicle, Ticket. Explain how a free spot is found fast, and what happens when two cars want the same one.", [("How would you add electric cars?", "A new kind of spot, without changing the other classes.")]),
 ("What happens after you type an address into the browser?", "DNS finds the IP address. The browser opens a TCP connection and makes it secure with TLS. It sends an HTTP request, gets the HTML, and loads the other files. Then it draws the page.", [("Which part can be cached?", "The DNS answer, the files, and often the page.")]),
 ("How would you test a login page?", "Right and wrong passwords, empty fields, very long texts, many wrong tries, a lost connection, two devices at once, a phone screen, a screen reader. Say which tests you would automate.", [("Which one would you do first?", "The normal way, because most people need it.")]),
 ("Tell me about a conflict in a team project.", "The situation, what each person wanted, how you found out why, and what you agreed on. Show respect for the other view.", []),
]

ABOUT = {
    "explanation": "Practice for the Microsoft online test and interviews: data structures, algorithms, operating systems, design and interview questions. These are new questions of the kinds that candidates report. They are not real test papers.",
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ("tree walk: O(n)", "Every node is visited once."), ("balanced search tree: O(log n) to find or add", "In a tree that is not balanced it can be O(n)."),
        ("quick sort: O(n log n) on average, O(n²) at worst", "A random pivot makes the worst case very unlikely."), ("binary search trees with n numbers = C(2n, n) / (n + 1)", "The Catalan numbers."),
    ]],
    "key_points": ["Learn trees, linked lists, matrices, strings, graphs and dynamic programming.", "Ask about special cases before you code: an empty input, one element, equal values.",
                   "Write clean code: good names, short functions, no repeated parts.", "Prepare one story about a mistake that made you better."],
}

# The subject of each question, in the same order. The letters are explained in question_sets.py.
AREAS = {"MCQ": "DDDSWQSWDDPPDP", "NUMBERS": "WRNNNDN"}
