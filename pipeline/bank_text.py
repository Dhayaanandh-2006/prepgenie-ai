"""The fixed questions of the built-in practice. See pipeline/bank.py.

CHOICES lines: question | right answer | wrong | wrong | wrong | reason
"""

def _lines(text):
    return [line for line in text.strip().splitlines() if line.strip()]


PASSAGE = "Read: “Solar panels work best when they face the sun directly. Dust on the glass blocks light, so panels in dry areas need regular cleaning. Cloudy days reduce the output but do not stop it.” "

CHOICES = [
    (r"synonym", _lines("""
Choose the word closest in meaning to ABUNDANT.|Plentiful|Rare|Weak|Late|Abundant means available in large amounts.
Choose the word closest in meaning to CANDID.|Frank|Sweet|Hidden|Careful|A candid person speaks openly and honestly.
Choose the word closest in meaning to DILIGENT.|Hardworking|Lazy|Clever|Proud|Diligent means showing steady, careful effort.
Choose the word closest in meaning to OBSOLETE.|Outdated|Modern|Hard|Useful|Obsolete things are no longer used.
Choose the word closest in meaning to BRIEF.|Short|Bright|Clear|Heavy|Brief means lasting a short time.
Choose the word closest in meaning to HOSTILE.|Unfriendly|Generous|Sick|Quiet|Hostile means acting like an enemy.
Choose the word closest in meaning to MITIGATE.|Lessen|Copy|Increase|Travel|To mitigate harm is to make it less severe.
Choose the word closest in meaning to PRUDENT.|Wise|Rude|Quick|Poor|Prudent means careful and sensible.""")),
    (r"antonym", _lines("""
Choose the opposite of EXPAND.|Contract|Extend|Swell|Explain|Expand means grow; contract means shrink.
Choose the opposite of TRANSPARENT.|Opaque|Clear|Thin|Glassy|Light passes through transparent things but not opaque ones.
Choose the opposite of ANCIENT.|Modern|Old|Historic|Large|Ancient means very old.
Choose the opposite of SCARCE.|Abundant|Rare|Scared|Empty|Scarce means in short supply.
Choose the opposite of VOLUNTARY.|Compulsory|Willing|Free|Helpful|Voluntary acts are done by choice.
Choose the opposite of FRAGILE.|Sturdy|Delicate|Light|Broken|Fragile things break easily.
Choose the opposite of ARTIFICIAL.|Natural|False|Clever|Shiny|Artificial means made by people.
Choose the opposite of CONCEAL.|Reveal|Hide|Cover|Protect|Conceal means hide.""")),
    (r"tense", _lines("""
She ____ in this office since 2020.|has been working|is working|works|was working|Use the present perfect continuous for an action that began in the past and still goes on.
When I reached the station, the train ____.|had left|has left|leaves|will leave|Use the past perfect for the earlier of two past actions.
Water ____ at 100 °C at sea level.|boils|is boiling|boiled|has boiled|Use the simple present for general facts.
By next June, they ____ the bridge.|will have completed|complete|completed|are completing|Use the future perfect for an action finished before a future time.
I ____ dinner when the phone rang.|was cooking|cook|have cooked|will cook|Use the past continuous for an action that was interrupted.""")),
    (r"agreement", _lines("""
Each of the students ____ a laptop.|has|have|are having|were having|“Each” is singular.
Neither the manager nor the employees ____ present.|were|was|is|has been|With “neither … nor”, the verb agrees with the nearer subject.
The list of items ____ on the desk.|is|are|were|have been|The subject is “list”, not “items”.
Mathematics ____ my favourite subject.|is|are|were|have been|Names of subjects are singular.
Ten kilometres ____ a long way to walk.|is|are|were|have been|A distance taken as one amount is singular.""")),
    (r"preposition", _lines("""
She is good ____ mathematics.|at|in|on|for|We say “good at” a skill.
The meeting is ____ Monday.|on|in|at|by|Use “on” with days.
He has lived here ____ 2015.|since|for|from|by|Use “since” with a starting point in time.
The book was written ____ a teacher.|by|from|with|of|Use “by” for the person who does the action.
This pen is different ____ that one.|from|to|with|of|The standard phrase is “different from”.""")),
    (r"voice", _lines("""
Change to passive: “The chef cooks the meal.”|The meal is cooked by the chef.|The meal was cooked by the chef.|The meal cooks the chef.|The meal is cooking by the chef.|Simple present passive = is/are + past participle.
Change to passive: “They have finished the work.”|The work has been finished by them.|The work was finished by them.|The work is finished by them.|The work had finished them.|Present perfect passive = has/have been + past participle.
Change to active: “The window was broken by Ravi.”|Ravi broke the window.|Ravi breaks the window.|Ravi has broken the window.|Ravi was breaking the window.|“Was broken” is simple past, so the active verb is “broke”.
Change to passive: “She is writing a letter.”|A letter is being written by her.|A letter is written by her.|A letter was being written by her.|A letter has been written by her.|Present continuous passive = is/are being + past participle.""")),
    (r"indirect speech", _lines("""
Change to indirect speech: He said, “I am tired.”|He said that he was tired.|He said that I am tired.|He says that he is tired.|He said that he is being tired.|After a past verb, “am” becomes “was”.
Change to indirect speech: She said, “I will call you tomorrow.”|She said that she would call me the next day.|She said that she will call me tomorrow.|She said that I would call her the next day.|She says she would call me yesterday.|“Will” becomes “would” and “tomorrow” becomes “the next day”.
Change to indirect speech: He asked, “Where do you live?”|He asked me where I lived.|He asked me where do I live.|He asked me where did I live.|He told me where I live.|A reported question uses normal word order.
Change to indirect speech: The teacher said, “Sit down.”|The teacher told them to sit down.|The teacher said that sit down.|The teacher told them sitting down.|The teacher asked that they sat.|Report a command with “told … to”.""")),
    (r"reading comprehension", [PASSAGE + line for line in _lines("""
Why do panels in dry areas need cleaning?|Dust blocks the light|Rain damages them|The glass melts|They face away from the sun|The passage says that dust on the glass blocks light.
What happens on cloudy days?|The output falls|The output stops|The output doubles|The panels turn away|Clouds “reduce the output but do not stop it”.
When do panels work best?|When they face the sun directly|When they are dusty|When it is cloudy|When they lie in shade|This is stated in the first sentence.
Which statement follows from the passage?|Light reaching the panel affects its output|Panels work only in dry areas|Cleaning makes clouds go away|Panels never need care|Dust and clouds both reduce the light, and so the output.""")]),
    (r"blood relation", _lines("""
A is B’s father and B is C’s father. How is A related to C?|Grandfather|Father|Uncle|Brother|The father of a father is a grandfather.
Pointing to a man, Rita says, “He is the only son of my mother’s father.” How is the man related to Rita?|Uncle|Father|Brother|Cousin|The only son of her mother’s father is her mother’s brother.
P is Q’s sister. Q is R’s son. How is P related to R?|Daughter|Mother|Sister|Niece|P and Q have the same parent R, and P is female.
X is the brother of Y. Y is the mother of Z. How is X related to Z?|Uncle|Father|Grandfather|Cousin|A mother’s brother is an uncle.
“Your mother’s husband is my father,” says Meena to Arun, whose parents are married to each other. How is Meena related to Arun?|Sister|Mother|Aunt|Cousin|They have the same father.
M is N’s daughter. N is the daughter of K. How is M related to K?|Granddaughter|Daughter|Niece|Sister|The daughter of a daughter is a granddaughter.""")),
    (r"coding and decoding|coding-decoding", _lines("""
If CAT is coded as DBU, how is DOG coded?|EPH|EPG|CNF|FQI|Each letter moves one step forward: D→E, O→P, G→H.
If BIRD is coded as DKTF, how is FISH coded?|HKUJ|GJTI|HKUI|DGQF|Each letter moves two steps forward.
If A = 1, B = 2 and so on, what is the total for BED?|11|10|12|9|2 + 5 + 4 = 11.
If TABLE is written as ELBAT, how is CHAIR written?|RIAHC|RAIHC|RIACH|CHRIA|The letters are written backwards.
If A is coded as Z, B as Y and C as X, how is DOG coded?|WLT|WLS|VLT|WMT|Each letter is replaced by its mirror in the alphabet: D→W, O→L, G→T.
If “red” is called “blue”, “blue” is called “green” and “green” is called “white”, what colour is a clear daytime sky called?|Green|Blue|White|Red|The sky is blue, and blue is called green.""")),
    (r"seating arrangement", _lines("""
A, B, C, D and E sit in a row facing north. C is in the middle, A is at the left end and B is next to A. D is at the right end. Who sits between C and D?|E|A|B|No one|The order is A, B, C, E, D.
P, Q, R and S sit around a square table, one on each side. P faces R. Who does Q face?|S|P|R|Cannot be known|P and R take opposite sides, so Q and S take the other two.
Five friends sit in a row. Ravi is to the right of Sam. Tom is to the left of Sam. Uma is at the right end. Vik is at the left end. Who is in the middle?|Sam|Tom|Ravi|Uma|The order is Vik, Tom, Sam, Ravi, Uma.
In a row of 20 students, Anu is 7th from the left. What is her position from the right?|14th|13th|15th|12th|20 − 7 + 1 = 14.""")),
    (r"syllogism", _lines("""
All cats are animals. All animals breathe. Which conclusion follows?|All cats breathe|All animals are cats|No cat breathes|Only cats breathe|Cats are inside animals, and animals are inside things that breathe.
All roses are flowers. Some flowers are red. Which conclusion must be true?|None of these|Some roses are red|All roses are red|No rose is red|The red flowers may or may not be roses.
No fish is a bird. All sparrows are birds. Which conclusion follows?|No sparrow is a fish|Some sparrows are fish|All birds are sparrows|All fish are sparrows|Sparrows are inside birds, which share nothing with fish.
Some pens are blue. All blue things are bright. Which conclusion follows?|Some pens are bright|All pens are bright|No pen is bright|All bright things are pens|The blue pens must be bright.""")),
    (r"calendar", _lines("""
If today is Monday, what day is it after 30 days?|Wednesday|Tuesday|Monday|Thursday|30 leaves remainder 2 when divided by 7.
How many odd days are there in a leap year?|2|1|0|3|366 = 52 × 7 + 2.
Which of these is a leap year?|2000|1900|2100|2022|A century year is a leap year only if 400 divides it.
If 1 January of an ordinary year is a Friday, what day is 31 December?|Friday|Saturday|Thursday|Sunday|An ordinary year has 52 weeks and 1 day, so it ends on the day it began.
If today is Saturday, what day was it 100 days ago?|Thursday|Friday|Wednesday|Monday|100 leaves remainder 2, so go back 2 days.""")),
    (r"logical puzzle", _lines("""
Three boxes are labelled Apples, Oranges and Mixed. Every label is wrong. Which box should you take one fruit from to label them all?|The box labelled Mixed|The box labelled Apples|The box labelled Oranges|Any box|That box is not mixed, so one fruit tells you what it holds. The rest follow.
A is taller than B. C is shorter than B. D is taller than A. Who is the shortest?|C|A|B|D|The order is D, A, B, C.
You have 8 balls. One is heavier. What is the smallest number of weighings on a balance that always finds it?|2|3|1|4|Weigh 3 against 3, then 1 against 1.
A snail climbs 3 m each day and slips 2 m each night in a 10 m well. On which day does it get out?|8th|10th|7th|9th|After 7 days and nights it is at 7 m. On day 8 it climbs 3 m and is out.""")),
    (r"analogy", _lines("""
Doctor : Hospital :: Teacher : ?|School|Book|Student|Lesson|Each person works in that place.
Pen : Write :: Knife : ?|Cut|Sharp|Kitchen|Steel|The second word is what the tool does.
Kilometre : Distance :: Kilogram : ?|Mass|Length|Time|Scale|The second word is what the unit measures.
Bird : Nest :: Bee : ?|Hive|Honey|Flower|Sting|The second word is the animal’s home.
4 : 16 :: 7 : ?|49|14|28|42|The second number is the square of the first.""")),
    (r"classification", _lines("""
Find the odd one out.|Carrot|Apple|Mango|Banana|A carrot is a root vegetable; the others are fruits.
Find the odd one out.|27|16|25|36|The others are perfect squares.
Find the odd one out.|Whale|Shark|Salmon|Tuna|A whale is a mammal; the others are fish.
Find the odd one out: 11, 13, 15, 17.|15|11|13|17|15 = 3 × 5; the others are prime.
Find the odd one out: Triangle, Square, Circle, Pentagon.|Circle|Triangle|Square|Pentagon|A circle has no straight sides.""")),
    (r"assumption", _lines("""
Statement: “Use our app to learn English at home.” What is assumed?|Some people want to learn English at home|Everyone knows English|Schools are closed|The app is free|An advertisement assumes that someone wants what it offers.
Statement: “Please switch off your phone in the hall.” What is assumed?|Some people may carry phones|Nobody owns a phone|Phones are dangerous|The hall sells phones|The request makes sense only if people may have phones.
Statement: “Carry an umbrella; the sky is dark.” What is assumed?|Dark clouds may bring rain|Umbrellas are cheap|It rains every day|The sun is harmful|The advice links a dark sky with possible rain.
Statement: “The bus fare is raised to cover the fuel cost.” What is assumed?|People will still use the bus|Fuel is free|Nobody uses buses|Buses will stop|A higher fare covers costs only if people keep paying it.""")),
    (r"statement and conclusion", _lines("""
Statement: “All employees who finished the training got a certificate. Raj got no certificate.” Raj is an employee. What follows?|Raj did not finish the training|Raj finished the training|Raj left the company|The training was hard|If he had finished it, he would have a certificate.
Statement: “The shop is open only on weekdays. Today the shop is open.” What follows?|Today is a weekday|Today is Sunday|The shop opens daily|Tomorrow it is closed|It can be open only on a weekday.
Statement: “Some students in the class play chess.” What follows?|At least one student plays chess|All students play chess|No student plays chess|Only students play chess|“Some” means at least one.
Statement: “No machine in the lab is new.” What follows?|Every machine in the lab is not new|Some machines there are new|The lab has no machines|All old machines are in the lab|This says the same thing in other words.""")),
    (r"cause and effect", _lines("""
(1) Heavy rain fell all night. (2) The low streets are flooded. Which is right?|1 is the cause and 2 is the effect|2 is the cause and 1 is the effect|Both are effects of one cause|They are not related|Heavy rain floods low streets.
(1) Many people bought fans. (2) The temperature rose sharply. Which is right?|2 is the cause and 1 is the effect|1 is the cause and 2 is the effect|Both are effects of one cause|They are not related|Hot weather makes people buy fans.
(1) Schools closed today. (2) Offices closed today. A cyclone warning was given for the city. Which is right?|Both are effects of one cause|1 is the cause and 2 is the effect|2 is the cause and 1 is the effect|They are not related|The warning is the common cause.""")),
    (r"critical reasoning", _lines("""
“Sales rose after our new advertisement, so the advertisement caused the rise.” Which fact weakens this most?|A rival shop closed in the same week|The advertisement was colourful|Sales are counted daily|The shop has two floors|The rival’s closing is another possible cause.
“This road is safe because no accident was reported last month.” What is the main weakness?|One month may be too short to judge|Roads are made of tar|Accidents are bad|Cars are fast|A small sample may not show the real risk.
“Students who sleep more score higher, so sleep improves scores.” Which fact supports this most?|Scores rose when the same students slept more|Some students do not sleep well|Exams are hard|Beds are comfortable|Changing only sleep and seeing scores rise supports the cause.
“All our customers are happy; none of the 5 who wrote to us complained.” What is the main weakness?|Five people may not represent all customers|Customers can write|Five is an odd number|Happy people buy more|The sample is small and chose itself.""")),
    (r"data sufficiency", _lines("""
Is x greater than 5? (1) x is greater than 3. (2) x is greater than 7.|Statement 2 alone is enough|Statement 1 alone is enough|Both are needed together|Even both are not enough|x > 7 means x > 5. x > 3 allows 4.
What is Ravi’s age? (1) Ravi is 4 years older than Sam. (2) Sam is 20.|Both are needed together|Statement 1 alone is enough|Statement 2 alone is enough|Even both are not enough|Sam is 20, so Ravi is 24. Neither one alone gives this.
Is the whole number n even? (1) n is divisible by 4. (2) n is less than 100.|Statement 1 alone is enough|Statement 2 alone is enough|Both are needed together|Even both are not enough|Every multiple of 4 is even.
What is the area of a rectangle? (1) Its length is 8 cm. (2) Its length is more than its breadth.|Even both are not enough|Statement 1 alone is enough|Statement 2 alone is enough|Both are needed together|The breadth is still unknown.""")),
    (r"mirror image", _lines("""
A clock without numbers shows 3:00 in a mirror. What is the real time?|9:00|3:00|6:00|12:00|Subtract from 12:00. 12:00 − 3:00 = 9:00.
A clock without numbers shows 4:20 in a mirror. What is the real time?|7:40|8:40|7:20|8:20|Subtract from 12:00, written as 11:60. 11:60 − 4:20 = 7:40.
Which of these capital letters looks the same in a vertical mirror?|A|B|F|R|A has a vertical line of symmetry.
Which word looks the same in a vertical mirror?|MOM|DAD|BOB|POP|M and O are symmetrical, and MOM is the same backwards.""")),
    (r"cubes|dice", _lines("""
On a standard die, opposite faces add up to 7. Which number is opposite 2?|5|4|6|3|7 − 2 = 5.
On a standard die, 1 is on top. Which number is at the bottom?|6|5|4|2|Opposite faces add up to 7.
How many edges does a cube have?|12|8|6|10|A cube has 6 faces, 8 corners and 12 edges.""")),
]

LISTS = [
    ("easy", "a = [1, 2, 3]\nb = a\nb.append(4)\nprint(a)\nprint(len(b))", "b = a does not copy the list. Both names point to the same list."),
    ("medium", "a = [5, 1, 4]\nb = sorted(a)\na.sort(reverse=True)\nprint(a, b)", "sorted() makes a new list. sort() changes the list itself."),
    ("easy", "nums = [10, 20, 30, 40, 50]\nprint(nums[1:4])\nprint(nums[-1])\nprint(nums[::-1])", "A slice stops before its end index. −1 is the last item. A step of −1 reverses."),
    ("medium", "squares = [x * x for x in range(6) if x % 2 == 0]\nprint(squares)\nprint(sum(squares))", "Only the even numbers 0, 2 and 4 are squared."),
    ("hard", "grid = [[0] * 2] * 2\ngrid[0][0] = 7\nprint(grid)", "[[0] * 2] * 2 repeats the same inner list, so both rows change."),
]
SEARCH = [
    ("medium", "nums = [2, 5, 8, 12, 16]\nlow, high, steps = 0, 4, 0\nwhile low <= high:\n    mid = (low + high) // 2\n    steps += 1\n    if nums[mid] == 12:\n        break\n    if nums[mid] < 12:\n        low = mid + 1\n    else:\n        high = mid - 1\nprint(mid, steps)", "The first middle is 8. The search moves right and finds 12 at index 3."),
    ("easy", "nums = [1, 3, 5, 7]\ntarget = 5\nprint(target in nums)\nprint(nums.index(target))", "in gives True or False. index() gives the first position."),
]
SORTS = [
    ("medium", "a = [3, 1, 2]\nfor i in range(len(a) - 1):\n    for j in range(len(a) - 1 - i):\n        if a[j] > a[j + 1]:\n            a[j], a[j + 1] = a[j + 1], a[j]\n    print(a)", "Bubble sort moves the largest remaining value to the end in each pass."),
    ("easy", "words = ['pear', 'fig', 'apple']\nprint(sorted(words))\nprint(sorted(words, key=len))", "The default order is alphabetical. key=len sorts by length."),
]
RECURSE = [
    ("easy", "def fact(n):\n    if n == 0:\n        return 1\n    return n * fact(n - 1)\nprint(fact(4))", "4 × 3 × 2 × 1 × 1 = 24. The base case stops the calls."),
    ("medium", "def show(n):\n    if n == 0:\n        return\n    print(n)\n    show(n - 1)\n    print(n)\nshow(2)", "The second print runs after the inner call returns, so the order turns around."),
    ("medium", "def digits(n):\n    if n < 10:\n        return n\n    return n % 10 + digits(n // 10)\nprint(digits(472))", "It adds the last digit to the digit sum of the rest: 2 + 7 + 4."),
]
STACKS = [
    ("easy", "stack = []\nfor x in [1, 2, 3]:\n    stack.append(x)\nprint(stack.pop())\nprint(stack)", "The last item pushed is the first one popped."),
    ("medium", "stack = []\nfor ch in '(()':\n    if ch == '(':\n        stack.append(ch)\n    else:\n        stack.pop()\nprint(len(stack))", "One opening bracket has no partner, so one item stays."),
]
QUEUES = [
    ("easy", "queue = [1, 2, 3]\nqueue.append(4)\nprint(queue.pop(0))\nprint(queue)", "pop(0) removes the item that came first."),
    ("medium", "queue = ['A']\ngraph = {'A': 'BC', 'B': 'D', 'C': '', 'D': ''}\norder = ''\nwhile queue:\n    node = queue.pop(0)\n    order += node\n    queue += graph[node]\nprint(order)", "A queue visits the nodes level by level."),
]
DICTS = [
    ("easy", "ages = {'Asha': 20}\nages['Ravi'] = 22\nages['Asha'] = 21\nprint(ages)\nprint(ages.get('Sam', 0))", "Using an old key changes its value. get() gives the default when a key is missing."),
    ("medium", "count = {}\nfor ch in 'banana':\n    count[ch] = count.get(ch, 0) + 1\nprint(count)", "Each letter is counted. A dictionary keeps the order in which keys were added."),
]
CLASSES = [
    ("easy", "class Animal:\n    def sound(self):\n        return 'some sound'\nclass Dog(Animal):\n    def sound(self):\n        return 'Woof'\nfor a in (Animal(), Dog()):\n    print(a.sound())", "Dog overrides sound(), so each object runs its own version."),
    ("medium", "class Counter:\n    total = 0\n    def __init__(self):\n        Counter.total += 1\nCounter()\nCounter()\nprint(Counter.total)", "total belongs to the class, so all objects share it."),
    ("medium", "class Account:\n    def __init__(self):\n        self._balance = 0\n    def add(self, x):\n        if x > 0:\n            self._balance += x\n        return self._balance\na = Account()\na.add(50)\nprint(a.add(-20))", "The method protects the balance, so the negative amount is ignored."),
]
FUNCS = [
    ("medium", "def add(x, items=[]):\n    items.append(x)\n    return items\nprint(add(1))\nprint(add(2))", "The default list is made only once, so both calls share it."),
    ("easy", "def f(a, b=2):\n    return a * b\nprint(f(3))\nprint(f(3, 5))", "b is 2 unless you give another value."),
    ("medium", "x = 1\ndef change():\n    x = 5\n    return x\nprint(change(), x)", "x inside the function is a new local variable."),
]
PROGRAMS = [
    (r"decorator", [("medium", "def twice(f):\n    def run(x):\n        return f(f(x))\n    return run\n@twice\ndef add3(n):\n    return n + 3\nprint(add3(1))", "@twice makes add3 run two times: 1 + 3 + 3."), *FUNCS[1:]]),
    (r"generator", [("medium", "def count():\n    n = 1\n    while n < 4:\n        yield n\n        n += 1\ng = count()\nprint(next(g))\nprint(list(g))", "next() takes the first value. list() takes the values that are left.")]),
    (r"python exception|exception handling in python", [("easy", "try:\n    print(10 / 0)\nexcept ZeroDivisionError:\n    print('error')\nfinally:\n    print('done')", "The division fails, so except runs. finally always runs."), ("medium", "try:\n    x = int('7')\nexcept ValueError:\n    print('bad')\nelse:\n    print(x + 1)", "else runs only when there was no error.")]),
    (r"python dict|hash table|hash map", DICTS), (r"python function", FUNCS),
    (r"binary search tree", [("medium", "tree = (8, (3, None, None), (10, None, None))\ndef walk(t):\n    if t:\n        walk(t[1])\n        print(t[0], end=' ')\n        walk(t[2])\nwalk(tree)", "Inorder walking of a binary search tree gives sorted values.")]),
    (r"binary search", SEARCH), (r"sorting", SORTS), (r"recursion|backtracking|depth first", RECURSE),
    (r"linked list", [("medium", "a = {'data': 1, 'next': None}\nb = {'data': 2, 'next': a}\nnode = b\nwhile node:\n    print(node['data'], end=' ')\n    node = node['next']", "b points to a, so 2 is printed before 1.")]),
    (r"stack", STACKS), (r"queue|breadth first|graph data", QUEUES),
    (r"heap", [("medium", "import heapq\nh = [5, 2, 8]\nheapq.heapify(h)\nheapq.heappush(h, 1)\nprint(heapq.heappop(h))\nprint(h[0])", "A min heap always gives the smallest value first.")]),
    (r"trie", [("medium", "trie = {}\nfor word in ['to', 'tea']:\n    node = trie\n    for ch in word:\n        node = node.setdefault(ch, {})\nprint(trie)", "Both words share the first letter t.")]),
    (r"dynamic programming", [("medium", "ways = [1, 1]\nfor i in range(2, 6):\n    ways.append(ways[i - 1] + ways[i - 2])\nprint(ways[5])", "Each value is the sum of the two before it.")]),
    (r"greedy", [("easy", "amount, used = 48, []\nfor coin in [20, 10, 5, 2, 1]:\n    while amount >= coin:\n        amount -= coin\n        used.append(coin)\nprint(used)", "The largest coin that fits is taken each time.")]),
    (r"time complexity", [("medium", "steps, n = 0, 16\nwhile n > 1:\n    n //= 2\n    steps += 1\nprint(steps)", "Halving 16 down to 1 takes log₂16 = 4 steps.")]),
    (r"python", [*LISTS, *DICTS, *FUNCS]), (r"^arrays?$", LISTS),
    (r"inheritance|polymorphism|encapsulation|abstraction|\boop\b|object oriented|solid principle", CLASSES),
]


def _p(level, question, examples, hints, solution, explanation, time, space):
    return {"question": question, "difficulty": level, "examples": [{"input": i, "output": o} for i, o in examples],
            "hints": hints, "language": "Python", "solution": solution, "explanation": explanation,
            "time_complexity": time, "space_complexity": space, "verified": True}


# Every solution is one function that takes the example input as its arguments.
second = _p("easy", "Write a function that returns the second largest different number in a list.", [("[4, 9, 2, 9]", "4"), ("[1, 2]", "1")], ["Repeated values count once.", "Keep the best two values while you read the list."],
  "def second(nums):\n    first = other = float('-inf')\n    for x in nums:\n        if x > first:\n            first, other = x, first\n        elif first > x > other:\n            other = x\n    return other", "One pass keeps the largest and the second largest value.", "O(n), because each number is read once.", "O(1)")
two_sum = _p("medium", "Given a list and a target, return the indexes of the two numbers that add up to the target.", [("[2, 7, 11, 15], 9", "[0, 1]"), ("[3, 2, 4], 6", "[1, 2]")], ["For x, the partner is target − x.", "Remember where you saw each number."],
  "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i", "A dictionary finds the partner without a second loop.", "O(n), because each lookup takes constant time on average.", "O(n)")
rotate = _p("easy", "Rotate a list to the right by k places.", [("[1, 2, 3, 4, 5], 2", "[4, 5, 1, 2, 3]"), ("[1, 2], 3", "[2, 1]")], ["k may be larger than the list.", "The last k items move to the front."],
  "def rotate(nums, k):\n    k %= len(nums)\n    return nums[-k:] + nums[:-k]", "The remainder removes full turns. Two slices are then joined.", "O(n), because every item is copied.", "O(n)")
search = _p("easy", "Search a sorted list for a target. Return its index, or -1 if it is missing.", [("[1, 4, 7, 9], 7", "2"), ("[1, 4, 7, 9], 5", "-1")], ["Compare with the middle item.", "Throw away half of the list each time."],
  "def search(nums, target):\n    low, high = 0, len(nums) - 1\n    while low <= high:\n        mid = (low + high) // 2\n        if nums[mid] == target:\n            return mid\n        if nums[mid] < target:\n            low = mid + 1\n        else:\n            high = mid - 1\n    return -1", "Each comparison removes half of the items.", "O(log n), because the range halves each time.", "O(1)")
brackets = _p("medium", "Check whether every bracket in a text is closed in the right order.", [("'{[()]}'", "True"), ("'(]'", "False")], ["The last bracket opened must be closed first.", "That is how a stack works."],
  "def valid(text):\n    pairs, stack = {')': '(', ']': '[', '}': '{'}, []\n    for ch in text:\n        if ch in '([{':\n            stack.append(ch)\n        elif ch in pairs:\n            if not stack or stack.pop() != pairs[ch]:\n                return False\n    return not stack", "Opening brackets go on a stack. Each closing one must match the top.", "O(n), because each character is handled once.", "O(n)")
stairs = _p("medium", "You climb 1 or 2 steps at a time. In how many ways can you climb n steps?", [("3", "3"), ("5", "8")], ["The last move was 1 step or 2 steps.", "ways(n) = ways(n − 1) + ways(n − 2)."],
  "def climb(n):\n    a, b = 1, 1\n    for _ in range(n - 1):\n        a, b = b, a + b\n    return b", "Only the last two results are needed.", "O(n), because the loop runs n − 1 times.", "O(1)")
subsets = _p("medium", "Return all subsets of a list of different numbers.", [("[1, 2]", "[[], [1], [2], [1, 2]]")], ["Each number is either taken or not.", "Add the new number to a copy of every subset so far."],
  "def subsets(nums):\n    result = [[]]\n    for x in nums:\n        result += [s + [x] for s in result]\n    return result", "Each number doubles the subsets.", "O(n × 2ⁿ), because there are 2ⁿ subsets to copy.", "O(n × 2ⁿ)")
power = _p("easy", "Find a to the power n (n ≥ 0) with recursion, using few multiplications.", [("2, 10", "1024"), ("3, 0", "1")], ["aⁿ = (aⁿᐟ²)² when n is even.", "The base case is n = 0."],
  "def power(a, n):\n    if n == 0:\n        return 1\n    half = power(a, n // 2)\n    return half * half * (a if n % 2 else 1)", "The power halves in each call.", "O(log n), because n halves each time.", "O(log n) for the calls")
sort = _p("medium", "Sort a list with merge sort.", [("[5, 2, 9, 1]", "[1, 2, 5, 9]")], ["Split the list into two halves.", "Merge two sorted lists by comparing their first items."],
  "def merge_sort(a):\n    if len(a) < 2:\n        return a\n    mid = len(a) // 2\n    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])\n    out, i, j = [], 0, 0\n    while i < len(left) and j < len(right):\n        if left[i] <= right[j]:\n            out.append(left[i])\n            i += 1\n        else:\n            out.append(right[j])\n            j += 1\n    return out + left[i:] + right[j:]", "The halves are sorted first and then merged.", "O(n log n): log n levels, and n work on each level.", "O(n)")
levels = _p("medium", "A graph is given as a dictionary. Return the smallest number of edges between two nodes, or -1.", [("{'A': ['B', 'C'], 'B': ['D'], 'C': [], 'D': []}, 'A', 'D'", "2")], ["Visit near nodes before far ones.", "Use a queue and remember visited nodes."],
  "def distance(graph, start, goal):\n    queue, seen = [(start, 0)], {start}\n    for node, steps in queue:\n        if node == goal:\n            return steps\n        for other in graph[node]:\n            if other not in seen:\n                seen.add(other)\n                queue.append((other, steps + 1))\n    return -1", "Breadth first search reaches each node by a shortest path.", "O(V + E), because each node and edge is used once.", "O(V)")
coins = _p("easy", "Pay an amount with coins of 10, 5, 2 and 1. Return the smallest number of coins.", [("18", "4"), ("7", "2")], ["Take the largest coin that fits.", "Division tells you how many times it fits."],
  "def coins(amount):\n    count = 0\n    for coin in (10, 5, 2, 1):\n        count += amount // coin\n        amount %= coin\n    return count", "For these coins, taking the largest one first is always best.", "O(1), because there are only four coins.", "O(1)")
words = _p("easy", "Count how often each letter appears in a word.", [("'noon'", "{'n': 2, 'o': 2}")], ["Use the letter as the key.", "get(key, 0) helps with new letters."],
  "def count(word):\n    result = {}\n    for ch in word:\n        result[ch] = result.get(ch, 0) + 1\n    return result", "The dictionary stores one counter for each letter.", "O(n), because each letter is read once.", "O(k) for k different letters")
reverse = _p("medium", "A linked list is written as nested pairs, like (1, (2, (3, None))). Return it reversed.", [("(1, (2, (3, None)))", "(3, (2, (1, None)))")], ["Keep the part you have already reversed.", "Move one node at a time to its front."],
  "def reverse(node):\n    done = None\n    while node:\n        value, node = node\n        done = (value, done)\n    return done", "Each node is placed in front of the reversed part.", "O(n), because each node is visited once.", "O(n), because new pairs are made")
bst = _p("medium", "A binary tree is written as (value, left, right). Check whether it is a binary search tree.", [("(5, (3, None, None), (8, None, None))", "True"), ("(5, (6, None, None), None)", "False")], ["Checking only the children is not enough.", "Pass down the allowed range."],
  "def is_bst(t, low=float('-inf'), high=float('inf')):\n    if t is None:\n        return True\n    value, left, right = t\n    return low < value < high and is_bst(left, low, value) and is_bst(right, value, high)", "Every node must stay inside the range set by its ancestors.", "O(n), because each node is checked once.", "O(h) for a tree of height h")
kth = _p("medium", "Return the k largest numbers of a list, largest first.", [("[4, 1, 9, 7], 2", "[9, 7]")], ["You do not need to sort everything.", "A heap of size k is enough."],
  "def largest(nums, k):\n    import heapq\n    heap = []\n    for x in nums:\n        heapq.heappush(heap, x)\n        if len(heap) > k:\n            heapq.heappop(heap)\n    return sorted(heap, reverse=True)", "The smallest value is dropped when the heap has more than k items.", "O(n log k), because each heap step costs log k.", "O(k)")

PROBLEMS = [
    (r"binary search tree", [bst]), (r"binary search", [search]), (r"sorting", [sort, second]),
    (r"heap", [kth]), (r"linked list", [reverse]), (r"stack", [brackets]), (r"trie|hash table|hash map|dictionar", [words, two_sum]),
    (r"queue|graph data|breadth first|depth first", [levels]), (r"dynamic programming", [stairs]), (r"greedy", [coins]),
    (r"backtracking", [subsets]), (r"recursion", [power, subsets]), (r"time complexity", [search, two_sum]),
    (r"python", [second, two_sum, rotate, words]), (r"^arrays?$", [second, two_sum, rotate]),
]

# The right Wikipedia article for topics whose plain name finds something else. "" = do not use Wikipedia.
ARTICLES = {
    **dict.fromkeys(["c", "c program", "c programs", "c programming", "c language", "c programming language"], "C (programming language)|C syntax"),
    "profit and loss": "Profit (accounting)|Income statement", "simple interest": "Interest", "ratio and proportion": "Ratio|Proportionality (mathematics)",
    "mixture and alligation": "Alligation", "partnership": "Partnership", "averages": "Average|Arithmetic mean", "problems on ages": "",
    "time and work": "", "pipes and cisterns": "", "time speed and distance": "Speed|Velocity", "problems on trains": "", "boats and streams": "",
    "number system": "Number|Integer", "hcf and lcm": "Greatest common divisor|Least common multiple", "mensuration": "Area|Volume",
    "height and distance": "Trigonometry", "coordinate geometry": "Analytic geometry", "permutations and combinations": "Permutation|Combination",
    "bar charts": "Bar chart", "pie charts": "Pie chart", "line graphs": "Line chart", "data tables": "Table (information)", "data sufficiency": "",
    "number series": "Sequence", "coding and decoding": "", "blood relations": "Kinship", "seating arrangement": "", "direction sense": "Cardinal direction",
    "clocks": "Clock angle problem|Clock face", "calendars": "Calendar|Leap year", "logical puzzles": "Logic puzzle", "classification reasoning": "",
    "statement and assumption": "", "statement and conclusion": "", "cause and effect": "Causality", "critical reasoning": "Critical thinking",
    "mirror images": "Mirror image", "paper folding": "", "pattern completion": "", "cubes and dice": "Cube|Dice", "synonyms": "Synonym", "antonyms": "Opposite",
    "english tenses": "Grammatical tense", "subject verb agreement": "Agreement (linguistics)", "english prepositions": "English prepositions",
    "active and passive voice": "Voice (grammar)|English passive voice", "direct and indirect speech": "Indirect speech", "reading comprehension": "Reading comprehension",
    "arrays": "Array (data structure)", "linked list": "Linked list", "stack data structure": "Stack (abstract data type)", "queue data structure": "Queue (abstract data type)",
    "heap data structure": "Heap (data structure)", "graph data structure": "Graph (abstract data type)|Graph theory", "recursion": "Recursion (computer science)",
    "sorting algorithms": "Sorting algorithm", "greedy algorithm": "Greedy algorithm", "python lists": "List (abstract data type)|Python syntax and semantics",
    "python dictionaries": "Associative array|Hash table", "python functions": "Function (computer programming)|Python syntax and semantics",
    "python decorators": "Python syntax and semantics|Decorator pattern", "python generators": "Generator (computer programming)", "python exceptions": "Exception handling (programming)",
    "java collections": "Java collections framework", "java inheritance": "Inheritance (object-oriented programming)|Java (programming language)", "java interfaces": "Interface (Java)",
    "java exception handling": "Exception handling (programming)", "java multithreading": "Thread (computing)|Java concurrency", "java strings": "String (computer science)",
    "pointers in c": "Pointer (computer programming)", "c structures": "Struct (C programming language)", "dynamic memory allocation in c": "C dynamic memory allocation",
    "c++ virtual functions": "Virtual function", "c++ templates": "Template (C++)", "sql joins": "Join (SQL)", "acid transactions": "ACID|Database transaction",
    "relational keys": "Primary key|Foreign key|Candidate key", "sql group by": "Group by (SQL)|Aggregate function", "process scheduling": "Scheduling (computing)",
    "deadlock": "Deadlock (computer science)", "paging": "Memory paging", "semaphores": "Semaphore (programming)", "threads and processes": "Thread (computing)|Process (computing)",
    "tcp and udp": "Transmission Control Protocol|User Datagram Protocol", "ip addressing": "IP address", "subnetting": "Subnet", "dns": "Domain Name System",
    "http and https": "HTTP|HTTPS", "encapsulation": "Encapsulation (computer programming)", "inheritance": "Inheritance (object-oriented programming)",
    "polymorphism": "Polymorphism (computer science)", "abstraction": "Abstraction (computer science)", "solid principles": "SOLID", "transformers": "Transformer",
    "semiconductor diode": "Diode", "logic gates": "Logic gate", "kirchhoff's laws": "Kirchhoff's circuit laws",
}
