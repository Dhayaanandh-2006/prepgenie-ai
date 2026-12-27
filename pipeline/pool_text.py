r"""New questions that several company sets share. pipeline/pool.py deals them out.

## letter of the subject (see SUBJECTS in question_sets.py)
level | question | right | wrong | wrong | wrong | reason        (\n starts a new line)
"""

CHOICES = r"""
## E
easy | Choose the word closest in meaning to VITAL. | Essential | Lively | Tiny | Useless | Something vital is needed; nothing works without it.
medium | Choose the word closest in meaning to CONCISE. | Short and clear | Long and detailed | Unclear | Correct | A concise report says much in few words.
medium | Choose the word closest in meaning to RELUCTANT. | Unwilling | Eager | Relaxed | Forgetful | A reluctant person does something without wanting to.
medium | Choose the word closest in meaning to AMBIGUOUS. | Having more than one meaning | Very large | Easy to see | Full of energy | An ambiguous sentence can be understood in two ways.
hard | Choose the word closest in meaning to PRAGMATIC. | Practical | Dreamy | Automatic | Strict | A pragmatic person looks for what works.
hard | Choose the word closest in meaning to UBIQUITOUS. | Found everywhere | Very rare | Unknown | Useful | Mobile phones are ubiquitous today: you see them everywhere.
medium | Choose the word closest in meaning to FEASIBLE. | Possible to do | Easy to break | Expensive | Funny | A feasible plan can really be carried out.
hard | Choose the word closest in meaning to CORROBORATE. | Confirm | Damage | Work together | Refuse | New facts that corroborate a story support it.
easy | Choose the word closest in meaning to ASSIST. | Help | Insist | Attend | Join | To assist somebody is to help them.
hard | Choose the word closest in meaning to TENACIOUS. | Not giving up | Nervous | Thin | Forgetful | A tenacious person holds on to a goal.
easy | Choose the opposite of TEMPORARY. | Permanent | Short | Modern | Early | Temporary things last for a short time only.
medium | Choose the opposite of ACCEPT. | Reject | Except | Receive | Expect | To reject is to say no. “Except” only sounds similar.
medium | Choose the opposite of RIGID. | Flexible | Strong | Cold | Heavy | Rigid things do not bend.
medium | Choose the opposite of OPTIMISTIC. | Pessimistic | Realistic | Hopeful | Energetic | An optimist expects good things, a pessimist bad ones.
hard | Choose the opposite of FRUGAL. | Wasteful | Poor | Hungry | Careful | A frugal person spends little.
hard | Choose the opposite of LUCID. | Confusing | Bright | Lucky | Loose | A lucid text is easy to understand.
easy | Choose the opposite of MINIMUM. | Maximum | Medium | Little | Minor | The minimum is the smallest value, the maximum the largest one.
hard | Choose the opposite of ADVERSITY. | Good fortune | Trouble | Adventure | Advertising | Adversity means difficult times.
easy | Fill in: He is ____ honest man. | an | a | the most | no article | The h in “honest” is silent, so the word begins with a vowel sound.
easy | Fill in: She goes to ____ university in Chennai. | a | an | the most | no article | “University” begins with the sound “yoo”, which is a consonant sound.
medium | Fill in: If I ____ you, I would accept the offer. | were | am | was being | had | An unreal condition uses “were” for every person.
medium | Fill in: If it rains tomorrow, we ____ the match. | will cancel | would cancel | cancelled | had cancelled | A possible condition in the future: “if” with the present, then “will”.
hard | Fill in: Had I known the answer, I ____ it. | would have written | will write | wrote | had written | “Had I known” means “if I had known”, so “would have” follows.
medium | Fill in: The team has been working on this project ____ three months. | for | since | from | during | “For” goes with a length of time.
medium | Fill in: She is senior ____ me in the office. | to | than | from | over | “Senior”, “junior” and “superior” go with “to”.
medium | Fill in: He insisted ____ paying the bill. | on | for | to | at | The phrase is “insist on”.
easy | Fill in: The train arrives ____ 6 o'clock. | at | on | in | by the | We say “at” with clock times.
medium | Fill in: The success of the plan depends ____ the weather. | on | from | of | with | The phrase is “depend on”.
hard | Fill in: The results are not consistent ____ our earlier tests. | with | to | from | on | The phrase is “consistent with”.
medium | Fill in: Please look ____ this word in the dictionary. | up | after | for the | into to | To look something up is to search for it in a book or online.
medium | Fill in: The meeting was put ____ until Friday. | off | out | up | in | To put off means to move to a later time.
hard | Fill in: We have run ____ of paper, so I cannot print. | out | off | away | down | To run out of something means that nothing is left.
easy | Fill in: This is the ____ road of the three. | longest | longer | long | most long | Three things are compared, so the highest form is needed.
medium | Fill in: The more you practice, the ____ you become. | better | best | good | well | “The more …, the better …” uses two comparative forms.
medium | Fill in: Neither of the answers ____ correct. | is | are | were | have been | “Neither” is singular.
medium | Fill in: The number of users ____ growing. | is | are | were | have been | “The number of” is singular. “A number of” would be plural.
hard | Fill in: A number of students ____ absent today. | are | is | was | has been | “A number of” means “several”, so it is plural.
easy | Which sentence is correct? | She doesn't like coffee. | She don't like coffee. | She doesn't likes coffee. | She not like coffee. | After “doesn't” the verb has no -s.
medium | Which sentence is correct? | I look forward to meeting you. | I look forward to meet you. | I am look forward to meeting you. | I look forward meeting you. | Here “to” is a preposition, so the -ing form follows.
medium | Which sentence is correct? | He gave me some useful advice. | He gave me some useful advices. | He gave me an useful advice. | He gave me many advices. | “Advice” cannot be counted, so it has no plural.
hard | Which sentence is correct? | One of my friends lives in Pune. | One of my friend lives in Pune. | One of my friends live in Pune. | One of my friend live in Pune. | “One of” needs a plural noun, but the verb belongs to “one”.
hard | Which sentence is correct? | Hardly had I sat down when the phone rang. | Hardly I had sat down when the phone rang. | Hardly had I sat down than the phone rang. | Hardly did I sat down when the phone rang. | After “hardly” the verb comes first, and “when” follows.
medium | Which sentence is correct? | The data was lost because nobody saved it. | The data was lost because nobody save it. | The data was lost because nobody saves it yesterday. | The data was lose because nobody saved it. | Both actions are in the past.
easy | Which word is spelled correctly? | Necessary | Neccessary | Necesary | Neccesary | One c and two s.
easy | Which word is spelled correctly? | Separate | Seperate | Separete | Seprate | Remember: there is “a rat” in sep-a-rat-e.
medium | Which word is spelled correctly? | Accommodation | Accomodation | Acommodation | Acomodation | Two c and two m.
medium | Which word is spelled correctly? | Occurrence | Occurence | Ocurrence | Occurance | Two c, two r, and -ence.
easy | What does “to break the ice” mean? | To start a friendly talk | To break a rule | To do something dangerous | To feel cold | It is said when people meet for the first time.
medium | What does “once in a blue moon” mean? | Very rarely | Every month | At night | Without a reason | A blue moon almost never happens.
medium | What does “to burn the midnight oil” mean? | To work late at night | To waste money | To cook at night | To become angry | People once needed oil lamps to work at night.
hard | What does “to cut corners” mean? | To do something badly to save time or money | To take a shorter road | To share something | To end a talk | Somebody who cuts corners leaves out steps.
hard | What does “to bite the bullet” mean? | To accept something unpleasant and do it | To fight | To eat fast | To make a mistake | It means to stop avoiding a hard thing.
medium | Which one word means “a person who can speak two languages”? | Bilingual | Linguist | Translator | Bisector | “Bi” means two. A linguist studies languages.
medium | Which one word means “something that cannot be read”? | Illegible | Illegal | Eligible | Invisible | “Illegible” is used for handwriting that nobody can read.
hard | Which one word means “a person who does something for the first time”? | Pioneer | Veteran | Successor | Amateur | A pioneer opens the way for others.
medium | Change to passive: “Somebody has stolen my bag.” | My bag has been stolen. | My bag was stolen by somebody has. | My bag is stolen. | My bag had stolen. | Present perfect passive: has been + third form.
medium | Change to indirect speech: He said, “I have finished.” | He said that he had finished. | He said that he has finished. | He said that I had finished. | He says that he had finished. | After a past verb, “have finished” becomes “had finished”.
hard | Put the parts in order: (P) that the bridge was safe (Q) the engineers (R) after many tests (S) were sure | R Q S P | Q P S R | P S Q R | S P R Q | After many tests the engineers were sure that the bridge was safe.
hard | Put the parts in order: (P) because the road (Q) we reached (R) was blocked (S) the office late | Q S P R | P R S Q | S Q R P | Q P S R | We reached the office late because the road was blocked.
medium | Read: “Tea grows best in cool, wet hills. Too much sun burns the leaves, so farmers plant tall trees between the rows.” Why do farmers plant tall trees? | To give shade | To bring rain | To sell the wood | To stop the wind | Too much sun burns the leaves, so the trees protect them from it.
medium | Read: “The new app saved the shop an hour a day. Even so, two workers still wrote every order on paper, in case the network failed.” Why did two workers use paper? | They wanted a safe copy | They could not read the screen | The app was slower | The owner told them to stop the app | They wrote on paper in case the network failed.
hard | Read: “Sales rose by 40% after the discount, but the profit fell.” What follows? | Each sale earned less money | Fewer things were sold | The discount was a mistake for every shop | The costs went down | More was sold and the profit still fell, so each sale brought less.
## R
easy | What comes next: 2, 6, 12, 20, 30, … ? | 42 | 40 | 36 | 44 | The gaps grow by 2: 4, 6, 8, 10, then 12.
medium | What comes next: 3, 4, 7, 11, 18, … ? | 29 | 25 | 28 | 36 | Each number is the sum of the two before it.
medium | What comes next: 1, 8, 27, 64, … ? | 125 | 100 | 81 | 128 | These are the cubes 1³, 2³, 3³, 4³, 5³.
hard | What comes next: 2, 3, 5, 9, 17, … ? | 33 | 31 | 34 | 29 | The gaps double: 1, 2, 4, 8, then 16.
medium | Which number does not fit: 3, 5, 11, 14, 17, 23? | 14 | 11 | 17 | 23 | All the others are prime numbers.
hard | Which number does not fit: 8, 27, 64, 100, 125? | 100 | 27 | 64 | 125 | All the others are cubes. 100 is only a square.
easy | What comes next: A, C, F, J, … ? | O | N | M | P | The steps grow: +2, +3, +4, then +5.
medium | What comes next: B2, D4, F6, H8, … ? | J10 | I9 | J9 | K10 | The letter moves by 2, and its place in the alphabet is the number.
hard | What comes next: ACE, BDF, CEG, … ? | DFH | DEF | DGI | EGI | Every letter moves one place forward.
medium | In a code, WATER is written XBUFS. How is EARTH written? | FBSUI | FBSTI | DZQSG | FCSUI | Every letter moves one place forward.
medium | In a code, ROAD is written URDG. How is CAR written? | FDU | FDT | EDU | DBS | Every letter moves three places forward.
hard | In a code, 3 7 2 means “tea is hot”, 7 4 9 means “hot sun shines” and 2 5 means “tea cup”. Which number means “is”? | 3 | 7 | 2 | 5 | Hot is 7 (in the first two) and tea is 2 (in the first and third). So 3 is left for “is”.
hard | If + means ×, × means −, − means ÷ and ÷ means +, what is 8 + 6 × 12 − 4 ÷ 5? | 50 | 14 | 45 | 40 | 8 × 6 − 12 ÷ 4 + 5 = 48 − 3 + 5 = 50.
easy | A is the brother of B. B is the sister of C. How is A related to C? | Brother | Sister | Uncle | Father | All three have the same parents, and A is a boy.
medium | P is the father of Q. Q is the sister of R. R is the mother of S. How is P related to S? | Grandfather | Uncle | Father | Brother | P is the father of R, and R is the mother of S.
medium | “His mother is the only daughter of my mother,” says a woman about a boy. Who is the woman? | The boy's mother | The boy's aunt | The boy's sister | The boy's grandmother | The only daughter of her mother is the woman herself.
hard | A is the son of B. C is B's husband. D is C's father. E is D's only grandchild. Who is E? | A | B | C | The brother of A | A is a grandchild of D, and there is only one.
easy | You face north, turn right, turn right again and then turn left. Which way do you face? | East | West | North | South | North → east → south → east.
medium | A girl walks 6 km south, 8 km east and 6 km north. How far is she from the start? | 8 km | 14 km | 20 km | 10 km | South and north cancel, so 8 km to the east are left.
medium | A man walks 5 km west, 12 km north. How far is he from the start in a straight line? | 13 km | 17 km | 7 km | 15 km | √(25 + 144) = √169 = 13.
hard | In the morning, just after sunrise, Ravi stands and his shadow falls to his right. Which way does he face? | South | North | East | West | The sun is in the east, so the shadow falls to the west. If west is on the right, he faces south.
medium | All managers are graduates. Some graduates are singers. Which conclusion is certain? | None of these | Some managers are singers | All singers are graduates | No manager is a singer | The singers among the graduates may or may not be managers.
medium | No phone is a book. All novels are books. Which conclusion is certain? | No novel is a phone | Some phones are novels | All books are novels | No book is a novel | A novel is a book, and no book is a phone.
hard | All A are B. No B is C. Some D are A. Which conclusion is certain? | Some D are not C | All D are B | No D is C | Some C are A | The D that are A are also B, and no B is C.
medium | In a queue, Meena is 12th from the front and 18th from the back. How many people are in the queue? | 29 | 30 | 31 | 28 | 12 + 18 − 1, because Meena is counted twice.
medium | In a class, Raj is 8th from the top and 23rd from the bottom among those who passed. 6 failed. How many are in the class? | 36 | 37 | 30 | 31 | Passed: 8 + 23 − 1 = 30. With 6 more it is 36.
hard | Six people sit around a table, all facing the middle. A is opposite D. B is directly right of A. C is opposite B. E is directly right of D. Who sits opposite E? | F | C | B | A | A–D and B–C are pairs, so E and F are left as the third pair.
medium | P is older than Q. R is younger than Q. S is older than P. Who is the second oldest? | P | S | Q | R | The order is S, P, Q, R.
hard | Four cards show A, K, 4 and 7. The rule says: “If a card has a vowel on one side, it has an even number on the other.” Which cards must you turn? | A and 7 | A and 4 | A only | All four | A can break the rule, and so can 7 if a vowel is behind it. K and 4 cannot.
medium | A clock shows 3:15. What is the angle between the hands? | 7.5° | 0° | 15° | 30° | The hour hand has moved a quarter of 30° past the 3.
medium | If 1 January is a Monday in a normal year, what day is 31 December? | Monday | Tuesday | Sunday | Wednesday | 365 = 52 × 7 + 1, so the last day is the same as the first one.
medium | What day of the week is it 100 days after a Friday? | Sunday | Saturday | Monday | Friday | 100 = 14 × 7 + 2, so two days after Friday.
medium | “Use Bright toothpaste for white teeth,” says an advertisement. What is assumed? | People want white teeth | Bright is the cheapest one | Nobody else sells toothpaste | White teeth are healthy | The offer works only if people want white teeth.
hard | “Many accidents happen at this crossing. The city will build a bridge for walkers.” What is assumed? | Walkers will use the bridge | Cars cause no accidents | The bridge is cheap | The crossing will be closed | Without walkers on the bridge the plan would not help.
medium | Book : Page is like House : … | Room | Garden | Street | Owner | A page is a part of a book, and a room is a part of a house.
medium | Thermometer : Temperature is like Barometer : … | Pressure | Rain | Speed | Height | Each device measures the second thing.
medium | Which word does not belong: Triangle, Square, Circle, Rectangle? | Circle | Triangle | Square | Rectangle | A circle has no corners.
hard | Is x greater than y? (1) x + y = 10. (2) x − y = 3. What do you need? | Statement 2 alone is enough | Statement 1 alone is enough | Both are needed | Even both are not enough | x − y = 3 is positive, so x is greater. The sum alone does not decide it.
hard | How old is Anu? (1) Anu is 4 years older than Bala. (2) Bala is twice as old as Chitra. What do you need? | Even both are not enough | Statement 1 alone is enough | Statement 2 alone is enough | Both together are enough | There is no real age in either of them.
hard | A cube is painted red and cut into 27 equal small cubes. How many have exactly two red sides? | 12 | 8 | 6 | 1 | They lie in the middle of the 12 edges.
hard | Five boxes are stacked. Red is above blue. Green is directly below blue. Yellow is on the top. White is at the bottom. Which one is in the middle? | Blue | Red | Green | White | From the top: yellow, red, blue, green, white.
## P
easy | Which part of a program turns source code into machine code before it runs? | The compiler | The interpreter | The debugger | The editor | An interpreter works line by line while the program runs.
easy | A loop must run once for each item of a list. Which loop fits best? | A for loop | An endless while loop | A do-while loop with a flag | A recursion without an end | The number of rounds is known, so a for loop is the clearest one.
medium | What is the scope of a variable? | The part of the program where it can be used | Its largest value | Its place in memory | Its type | A local variable, for example, can only be used in its own function.
medium | Two functions with the same name but different parameters are in one class. What is this called? | Overloading | Overriding | Recursion | Shadowing | Overriding would need a parent class and the same parameters.
medium | What does an exception handler such as try and catch do? | It reacts to an error, so that the program can go on | It removes all bugs | It makes the program faster | It stops the compiler from warning | The error is caught, and the program decides what to do next.
medium | What does the word “static” mean for a method in Java? | It belongs to the class, not to one object | It cannot be changed | It runs only once | It is private | You can call it without making an object first.
medium | What does “final” in front of a Java variable mean? | It can be set only once | It is deleted at the end | It is the last variable of the class | It is public | The value cannot be changed after it was set.
medium | What does the garbage collector in Java do? | It frees the memory of objects that nobody can reach any more | It deletes unused files | It removes unused variables from the source code | It closes open files at once | The programmer does not free the memory by hand.
hard | In Java, a == b is false but a.equals(b) is true for two strings. Why? | They are two objects with the same text | One of them is null | The texts have different lengths | equals ignores the text | == compares the places in memory, equals compares the text.
hard | What is the difference between a compile error and a run-time error? | The first is found before the program runs, the second while it runs | They are the same | The first is found by the user | The second is always a spelling mistake | Dividing by zero, for example, is only seen while the program runs.
easy | Which value does the expression 17 % 5 have in most languages? | 2 | 3 | 3.4 | 0 | % gives the rest: 17 = 3 × 5 + 2.
medium | What is the value of 5 & 3 for whole numbers? | 1 | 8 | 7 | 6 | 101 and 011 have only the last bit in common.
medium | What is the value of 5 ^ 3 in C or Java? | 6 | 125 | 1 | 7 | ^ is “exclusive or”: 101 and 011 give 110.
medium | What is the value of 1 << 4? | 16 | 4 | 5 | 8 | Each step to the left doubles the number.
hard | n & (n − 1) is 0 for a whole number n > 0. What does this tell you? | n is a power of two | n is odd | n is prime | n is negative | A power of two has exactly one 1 in binary, and n − 1 turns it off.
easy | What is the decimal value of the binary number 1011? | 11 | 13 | 9 | 7 | 8 + 0 + 2 + 1 = 11.
medium | What is the decimal number 47 in hexadecimal? | 2F | 3F | 2E | F2 | 47 = 2 × 16 + 15, and 15 is F.
medium | What is a pure function? | It gives the same result for the same input and changes nothing else | It has no parameters | It is written in one line | It calls itself | It does not depend on anything outside.
medium | What does version control such as Git help with? | Keeping every change, and working together on the same code | Making the code run faster | Finding a free server | Writing the tests | You can compare versions and go back to an older one.
medium | What is a unit test? | A small test of one part of the program | A test by the customer | A test of the whole system at once | A test of the speed only | It checks one function or class alone.
medium | What does an API describe? | How other programs can use a service or a library | The colours of a website | The salary of a programmer | The hardware of a server | It lists the calls, the inputs and the answers.
hard | A program is correct for small inputs, but prints a negative sum for large ones in C. What is the likely reason? | The int is too small and overflows | The loop never ends | The compiler is broken | printf cannot print sums | An int usually ends at 2147483647. A long long holds more.
hard | Why can 0.1 + 0.2 == 0.3 be false? | Many decimal fractions cannot be stored exactly in binary | The computer rounds up every sum | + works only for whole numbers | == compares only text | Compare with a small allowed difference instead.
medium | What does SDLC describe? | The steps from the first idea to the maintenance of a software | The speed of a data line | A programming language | A kind of database | It stands for Software Development Life Cycle.
medium | Which HTML tag makes a link to another page? | a | link | href | url | <a href="…"> makes the link. <link> loads files such as CSS.
## D
easy | Which data structure gives back the last thing that was put in first? | Stack | Queue | Array | Tree | Last in, first out.
easy | Which structure fits a waiting line at a ticket counter? | Queue | Stack | Tree | Heap | First in, first out.
easy | How long does it take to read the 500th item of an array? | O(1) | O(n) | O(log n) | O(n²) | The place in memory is calculated directly.
medium | How long does it take to find a value in a sorted array of n items with binary search? | O(log n) | O(n) | O(1) | O(n log n) | Every step throws away half of the items.
medium | An array is not sorted. How long does it take to find its largest value? | O(n) | O(log n) | O(1) | O(n²) | Every item must be looked at once.
medium | What is the time of two nested loops that both run from 1 to n? | O(n²) | O(2n) | O(n) | O(log n) | n rounds inside each of n rounds.
hard | A loop starts with i = 1 and doubles i until it is larger than n. What is its time? | O(log n) | O(n) | O(n²) | O(√n) | After k rounds i is 2ᵏ, so about log₂ n rounds are needed.
hard | An outer loop runs n times. Its inner loop runs i times for i = 1 to n. What is the time? | O(n²) | O(n) | O(n log n) | O(2ⁿ) | 1 + 2 + … + n = n(n + 1) / 2.
medium | Which sort always cuts the list in halves and joins sorted parts? | Merge sort | Bubble sort | Selection sort | Insertion sort | The joining step needs O(n) for each level.
medium | Which sort swaps neighbours until nothing is out of order? | Bubble sort | Merge sort | Quick sort | Heap sort | Large values move to the end like bubbles.
medium | What does it mean that a sort is stable? | Equal items keep their old order | It never crashes | It needs no extra memory | It takes the same time for every list | This matters if you sort by city first and by name later.
hard | Which sort can work in O(n) for exam marks from 0 to 100? | Counting sort | Quick sort | Heap sort | Merge sort | It only counts how often each of the 101 marks appears.
medium | What does a hash function do in a hash table? | It turns a key into a place in the table | It sorts the keys | It locks the data with a password | It deletes old keys | This is why a key is found without a search.
hard | Two keys get the same place in a hash table. What is a usual way out? | Keep a small list at this place | Delete the older key | Stop the program | Sort the table | This is called chaining. Another way is to look for the next free place.
easy | What is the top node of a tree called? | Root | Leaf | Edge | Child | A leaf is a node without children.
medium | A binary tree has a height of 4 levels. How many nodes can it have at most? | 15 | 16 | 8 | 31 | 1 + 2 + 4 + 8 = 2⁴ − 1.
medium | In which order does an inorder walk visit a binary tree? | Left, node, right | Node, left, right | Left, right, node | Level by level | In a search tree this gives the sorted order.
hard | The preorder walk of a tree is A B D E C and the inorder walk is D B E A C. What is the right child of the root? | C | B | D | E | A is the root. In the inorder walk only C stands right of A.
medium | Where is the smallest value of a binary search tree? | At the end of the left path | At the root | At the end of the right path | In any leaf | Smaller values always go to the left.
medium | What does a min heap give you in O(1)? | The smallest value | The largest value | The middle value | A sorted list | The smallest value always stands at the root.
hard | A heap is stored in an array that starts at index 0. Where is the left child of the item at index i? | 2i + 1 | 2i | i + 1 | 2i + 2 | The right child is at 2i + 2.
medium | Which way to store a graph saves memory if there are few edges? | Lists of neighbours | A matrix of n × n | A sorted array | A stack | The matrix always needs n² places.
hard | Which algorithm finds the cheapest way in a graph if all costs are positive? | Dijkstra | Depth first search | Kruskal | Binary search | Kruskal finds the cheapest tree, not the cheapest way.
hard | A graph has 6 nodes and is a tree. How many edges does it have? | 5 | 6 | 15 | 12 | A tree with n nodes has n − 1 edges.
medium | How do you delete the first node of a singly linked list? | Move the head to the second node | Move all items one place | Set the last node to null | Sort the list first | Only one pointer changes, so it takes O(1).
hard | You are given only a pointer to a node in the middle of a singly linked list. Why is it hard to delete it in the normal way? | You do not know the node before it | The list is too long | Nodes cannot be deleted | The node has no value | The node before it must point to the next one.
medium | How do you turn 3 + 4 × 2 into postfix form? | 3 4 2 × + | 3 4 + 2 × | + 3 × 4 2 | 3 + 4 2 × | × comes first, and then the 3 is added.
medium | What is the value of the postfix expression 6 2 / 3 +? | 6 | 9 | 1.2 | 4 | 6 / 2 = 3, and 3 + 3 = 6.
medium | You push 1, 2, 3 on a stack, pop once, push 4 and pop twice. What is left? | 1 | 2 | 1 and 2 | 4 | 3 is popped, then 4 and 2. Only 1 stays.
hard | How can you build a queue with two stacks? | Put new items on one stack, and move all to the other one when the front is needed | Use only the first stack and sort it | It is not possible | Put every item on both stacks | Moving the items turns their order around.
medium | What does dynamic programming save? | The results of smaller problems | The source code | The input file | The colours of nodes | A result that was found once is not calculated again.
hard | How many comparisons does it need to find both the smallest and the largest of n numbers in the clever way? | About 3n / 2 | About 2n | About n² | About log n | Compare the numbers in pairs first, then the smaller ones with the minimum and the larger ones with the maximum.
hard | Which problem is solved by a sliding window? | The largest sum of k numbers next to each other | The shortest way in a graph | Sorting a list | The height of a tree | When the window moves, one number comes in and one goes out.
## Q
easy | Which SQL word filters rows before they are grouped? | WHERE | HAVING | ORDER BY | LIMIT | HAVING filters the groups afterwards.
easy | Which SQL command adds a new row? | INSERT | UPDATE | ALTER | CREATE | UPDATE changes rows that already exist.
easy | Which SQL word removes repeated rows from a result? | DISTINCT | UNIQUE | SINGLE | GROUP | UNIQUE is a rule for a column, not for a result.
medium | Which command adds a new column to a table? | ALTER TABLE | UPDATE | INSERT INTO | MODIFY ROW | The structure of the table changes, not its rows.
medium | What does COUNT(phone) count? | The rows in which phone is not NULL | All rows | The different phone numbers | The digits of the phone numbers | COUNT(*) would count all rows.
medium | How do you find rows in which the city is missing? | WHERE city IS NULL | WHERE city = NULL | WHERE city = '' OR 0 | WHERE city NOT | Nothing is equal to NULL, so “= NULL” is never true.
medium | What does LIKE 'A%' find? | Texts that begin with A | Texts that end with A | Texts that contain A anywhere | Exactly the text A% | % stands for any number of letters.
hard | Which query gives each department with its average salary, but only above 50000? | SELECT dept, AVG(salary) FROM emp GROUP BY dept HAVING AVG(salary) > 50000 | SELECT dept, AVG(salary) FROM emp WHERE AVG(salary) > 50000 | SELECT dept, salary FROM emp GROUP BY salary > 50000 | SELECT dept FROM emp ORDER BY AVG(salary) > 50000 | An average can only be tested after grouping, with HAVING.
medium | What does an INNER JOIN return? | Only rows that have a partner in both tables | All rows of the left table | All rows of both tables | Only rows without a partner | A LEFT JOIN would keep all rows of the left table.
hard | A table has 4 rows and another one has 5 rows. How many rows does a CROSS JOIN give? | 20 | 9 | 5 | 4 | Every row meets every other row: 4 × 5.
medium | What does ROLLBACK do? | It takes back the changes of the open transaction | It saves the changes | It deletes the table | It restores last week's backup | COMMIT saves the changes for good.
medium | What does the A in ACID stand for? | Atomicity: all steps or none | Accuracy: no wrong numbers | Access: only for users with a password | Automation: no work by hand | Money must not leave one account without reaching the other.
hard | What does the I in ACID protect against? | Transactions that disturb each other | A power cut | Wrong passwords | Missing columns | Isolation: each transaction works as if it were alone.
hard | Which normal form asks that every column depends only on the key, and not on another normal column? | Third normal form | First normal form | Second normal form | No normal form | A column that depends on another normal column is moved to its own table.
medium | What is asked by the first normal form? | One single value in each cell | No repeated rows in any query | A number as the key | At least two tables | A list of phone numbers in one cell breaks it.
medium | What is a view? | A saved query that is used like a table | A copy of the whole database | A picture of a table | A key | The view holds no data of its own in general.
medium | What is a candidate key? | A column, or several, that could be the primary key | A key from another table | A key that may repeat | The password of the database | One of the candidate keys is chosen as the primary key.
hard | Why does an index not help much for a column with only the values “yes” and “no”? | Half of the table must still be read | Text cannot be indexed | The index deletes one value | An index works only for numbers | An index is useful if it leaves only a few rows.
medium | What does ORDER BY salary DESC LIMIT 3 return? | The 3 rows with the highest salary | The 3 lowest salaries | Every third row | Salaries under 3 | DESC starts with the largest value.
hard | A foreign key has ON DELETE CASCADE. What happens when the parent row is deleted? | The rows that belong to it are deleted too | The delete is refused | The child rows get the value 0 | Nothing | CASCADE carries the delete to the child table.
medium | What is the difference between SQL and NoSQL databases? | SQL uses fixed tables, NoSQL often uses flexible documents or key-value pairs | NoSQL cannot store text | SQL works only on one computer | There is none | Both have their place: tables fit strict data, documents fit changing data.
medium | What does UNION do? | It puts two results under each other and removes repeated rows | It joins the columns of two tables | It multiplies two tables | It finds the rows that are only in one table | UNION ALL would keep the repeated rows.
## S
easy | What is the main job of an operating system? | To manage the hardware and give programs what they need | To write programs | To protect only from viruses | To show websites | It shares the CPU, the memory and the devices.
medium | What is the difference between a process and a thread? | Threads of one process share its memory | A thread is always slower | A process lives inside a thread | There is none | Each process has its own memory.
medium | What happens in a context switch? | The CPU saves the state of one process and loads another one | A program is installed | The memory is cleared | The computer restarts | It costs time, so it should not happen too often.
medium | Which scheduling gives the smallest average waiting time if all burst times are known? | Shortest job first | First come, first served | Round robin | Random order | Short jobs do not have to wait for long ones.
medium | What is a page fault? | The page that is needed is not in the main memory | A broken memory chip | An error in a web page | A full disk | The system then loads the page from the disk.
hard | What is thrashing? | The system spends more time moving pages than working | A process uses the CPU alone | Two processes wait for each other | The disk is formatted | It happens when there is too little memory for the active processes.
hard | Which page is replaced by LRU? | The one that was not used for the longest time | The one that was loaded first | The one that is needed last in the future | A random one | LRU means least recently used.
medium | Pages of a fixed size are used for the memory. What is wasted inside the last page? | Internal fragmentation | External fragmentation | Cache memory | Virtual memory | The process does not fill its last page completely.
medium | Two processes wait for each other for ever. What is this called? | Deadlock | Starvation | Race condition | Paging | In starvation only one process waits, because others are always preferred.
hard | Two threads add 1 to the same variable at the same time, and one step gets lost. What is this called? | Race condition | Deadlock | Page fault | Overflow | The result depends on who is faster. A lock prevents it.
medium | What is a critical section? | A part of the code that only one thread may run at a time | The first line of a program | The part with the most bugs | The kernel | It uses data that is shared.
hard | What is the Banker's algorithm for? | To avoid a deadlock before it happens | To find the shortest job | To count money safely | To choose a page | It gives a resource only if a safe order still exists.
medium | What does the kernel mode allow? | Direct access to the hardware | Only programs with windows | Faster typing | Work without memory | Normal programs run in user mode and must ask the kernel.
medium | What is a system call? | A request of a program to the operating system | A phone call to the support | A call between two normal functions | An error message | Opening a file is an example.
medium | What is virtual memory? | Disk space is used, so that programs can be larger than the main memory | Memory on the internet | The memory of the graphics card | A copy of the main memory | Pages that are not needed now are kept on the disk.
hard | A CPU is used only 30% although many processes are loaded and the disk is always busy. What is the likely reason? | They wait for input and output | There are too many CPUs | The kernel is too small | The page size is 0 | Processes that wait for a device do not use the CPU.
medium | Which Linux command lists the files of a folder? | ls | cd | pwd | rm | cd changes the folder, and pwd shows its name.
medium | Which Linux command shows the running processes? | ps | cp | cat | chmod | top shows them too, and updates the list.
## W
easy | What does DNS do? | It finds the IP address that belongs to a name | It protects a network | It gives a website its colours | It sends mail | Without it you would have to type numbers.
medium | What does DHCP do? | It gives a device an IP address automatically | It turns names into addresses | It encrypts web pages | It copies files | This happens when you join a WLAN, for example.
medium | How many layers does the OSI model have? | 7 | 4 | 5 | 6 | From physical up to application. The TCP/IP model has 4.
medium | Which layer of the OSI model finds the way between networks? | Network layer | Transport layer | Data link layer | Physical layer | Routers work with IP addresses on this layer.
medium | What are the three steps that open a TCP connection? | SYN, SYN-ACK, ACK | SYN, ACK, FIN | HELLO, OK, GO | GET, POST, PUT | It is called the three-way handshake.
medium | Which transport does a normal web page use, so that nothing gets lost? | TCP | UDP | ARP | ICMP | TCP numbers the packets and sends lost ones again.
medium | How long is an IPv4 address? | 32 bits | 16 bits | 64 bits | 128 bits | IPv6 has 128 bits.
medium | What does a switch use to send a frame to the right port? | The MAC address | The IP address | The name of the website | The port number of TCP | A router uses the IP address.
hard | What does ARP find? | The MAC address for a known IP address | The IP address for a name | The fastest route | A free port | It works inside the local network.
medium | Which HTTP status means that the server itself had an error? | 500 | 404 | 200 | 301 | Codes that begin with 5 are errors of the server.
medium | What does HTTPS add to HTTP? | Encryption and a check of who the server is | More speed | Larger pictures | A database | It uses TLS.
medium | Which HTTP method is normally used to read data without changing anything? | GET | POST | PUT | DELETE | POST sends new data to the server.
hard | How many addresses can devices use in a /28 network? | 14 | 16 | 30 | 28 | 4 bits are left: 2⁴ − 2 = 14.
medium | What does a firewall do? | It lets only the allowed traffic through | It speeds up the network | It cools the server | It saves web pages | It checks each packet against its rules.
hard | What does ping measure? | If a device answers, and how long the way there and back takes | The speed of a download | The number of users | The strength of the WLAN | It uses ICMP messages.
hard | Why does TCP use a window? | To send several packets before an answer must arrive | To show the data | To hide the address | To find the shortest way | The receiver says how much it can take.
## L
easy | When is the output of an AND gate 1? | Only if all inputs are 1 | If at least one input is 1 | If the inputs are different | If all inputs are 0 | One 0 is enough to make the output 0.
easy | When is the output of a two-input XOR gate 1? | If the inputs are different | If both inputs are 1 | If both inputs are 0 | Always | 0 and 1, or 1 and 0.
medium | What is A + A·B in its simplest form? | A | B | A + B | A·B | If A is 1, the result is 1. If A is 0, it is 0.
medium | What is A + A′·B in its simplest form? | A + B | A | B | A·B | If A is 0, only B decides. If A is 1, the result is 1.
medium | What is (A·B)′ after De Morgan's rule? | A′ + B′ | A′·B′ | A + B | A·B′ | The bar is split, and AND becomes OR.
hard | What is (A + B)·(A + B′) in its simplest form? | A | B | A·B | 1 | A + B·B′ = A + 0.
medium | How many NAND gates with two inputs are needed for one AND gate? | 2 | 1 | 3 | 4 | One NAND, and a second one that turns the result around.
hard | How many NAND gates with two inputs are needed for one OR gate? | 3 | 2 | 4 | 5 | Two turn the inputs around, and the third one joins them.
hard | How many NAND gates with two inputs are needed for one XOR gate? | 4 | 2 | 3 | 6 | The well known circuit shares one NAND of both inputs.
medium | A NAND gate gets the same signal on both inputs. What does it do? | It works like a NOT gate | It works like a wire | The output is always 1 | The output is always 0 | (A·A)′ = A′.
medium | How many rows has the truth table of a circuit with 4 inputs? | 16 | 8 | 4 | 32 | 2⁴ = 16.
hard | A signal A is 1 0 1 1 over four clock steps and B is 1 1 0 1. What does an XNOR gate give? | 1 0 0 1 | 0 1 1 0 | 1 1 1 1 | 1 0 1 1 | XNOR is 1 when both are equal.
medium | How many select lines does a multiplexer with 8 inputs need? | 3 | 8 | 4 | 2 | 2³ = 8.
medium | What are the sum and the carry of a half adder with the inputs A and B? | A XOR B, and A AND B | A OR B, and A AND B | A AND B, and A XOR B | A XOR B, and A OR B | 1 + 1 gives sum 0 and carry 1.
hard | A flip-flop divides the clock by 2. How many of them divide a clock of 16 MHz down to 1 MHz? | 4 | 16 | 8 | 3 | 16 → 8 → 4 → 2 → 1.
hard | What is the two's complement of 0101 with 4 bits? | 1011 | 1010 | 0110 | 1101 | Turn all bits around (1010) and add 1.
## A
easy | A bag holds 3 red and 5 blue balls. One is taken. How likely is red? | 3/8 | 3/5 | 5/8 | 1/3 | 3 good cases out of 8.
medium | Two coins are thrown. How likely is at least one head? | 3/4 | 1/2 | 1/4 | 1 | Only “tail, tail” has no head: 1 − 1/4.
medium | Two dice are thrown. How likely is a sum of 7? | 1/6 | 1/12 | 7/36 | 1/7 | 6 of the 36 pairs give 7.
hard | One of 100 people has an illness. A test finds it always, but it is also wrong for 1% of the healthy people. A person has a positive test. How likely is the illness, roughly? | 50% | 99% | 1% | 10% | About 1 true and 1 false result for 100 people.
hard | Two children: at least one is a boy. How likely are two boys, if both sexes are equally likely? | 1/3 | 1/2 | 1/4 | 2/3 | Boy-boy, boy-girl and girl-boy are possible, and one of them fits.
medium | The variance of a list is 25. What is the standard deviation? | 5 | 25 | 625 | 12.5 | It is the square root of the variance.
medium | 10 is added to every number of a list. What happens to the variance? | It stays the same | It grows by 10 | It grows by 100 | It doubles | The distances between the numbers do not change.
hard | Every number of a list is doubled. What happens to the variance? | It becomes 4 times as large | It doubles | It stays the same | It becomes half | The distances double, and the variance uses their squares.
medium | Events A and B are independent, P(A) = 0.5 and P(B) = 0.4. What is P(A and B)? | 0.2 | 0.9 | 0.1 | 0.7 | Independent events are multiplied.
hard | P(A) = 0.5, P(B) = 0.4 and P(A and B) = 0.2. What is P(A or B)? | 0.7 | 0.9 | 0.2 | 0.1 | 0.5 + 0.4 − 0.2, because the common part is counted twice.
"""

# (level, language, code, output, explanation)   In C the code is the inside of main(); functions stand before a line ---
PROGRAMS = [
    ("easy", "C", 'int a = 7, b = 2;\nprintf("%d %d %.1f", a / b, a % b, (float)a / b);', "3 1 3.5", "Two ints give a whole number. The cast makes the third division exact."),
    ("easy", "C", 'int i;\nfor (i = 10; i > 0; i -= 3)\n    printf("%d ", i);', "10 7 4 1", "i falls by 3 in each round and stops when it is not above 0."),
    ("medium", "C", 'int x = 4;\nint y = ++x * 2;\nprintf("%d %d", x, y);', "5 10", "++x adds 1 first, so 5 is multiplied by 2."),
    ("medium", "C", 'int n = 1234, s = 0;\nwhile (n > 0) {\n    s = s * 10 + n % 10;\n    n /= 10;\n}\nprintf("%d", s);', "4321", "Each round takes the last digit of n and puts it at the end of s."),
    ("medium", "C", 'int a[] = {5, 10, 15, 20};\nint *p = a + 1;\nprintf("%d %d", *p, p[2]);', "10 20", "p points to the second item, so p[2] is a[3]."),
    ("medium", "C", 'char s[] = "Code";\ns[0] = \'M\';\nprintf("%s %c", s, s[3]);', "Mode e", "The first letter changes. s[3] is the fourth letter."),
    ("hard", "C", 'int a[2][3] = {{1, 2, 3}, {4, 5, 6}};\nprintf("%d %d", *(*(a + 1) + 2), a[0][1]);', "6 2", "*(a + 1) is the second row, and + 2 goes to its third item."),
    ("medium", "C", 'void swap(int *a, int *b) {\n    int t = *a;\n    *a = *b;\n    *b = t;\n}\n---\nint x = 3, y = 8;\nswap(&x, &y);\nprintf("%d %d", x, y);', "8 3", "The function gets the addresses, so it changes the real variables."),
    ("medium", "C", 'int next() {\n    static int n = 5;\n    return n += 2;\n}\n---\nint a = next(), b = next();\nprintf("%d %d", a, b);', "7 9", "A static variable keeps its value between two calls."),
    ("hard", "C", 'int f(int n) {\n    if (n <= 1) return 1;\n    return f(n - 1) + f(n - 2);\n}\n---\nprintf("%d", f(5));', "8", "f(0) to f(5) are 1, 1, 2, 3, 5, 8."),
    ("medium", "C", 'int i, j;\nfor (i = 1; i <= 3; i++) {\n    for (j = 1; j <= i; j++)\n        printf("%d", j);\n    printf(" ");\n}', "1 12 123", "The inner loop runs i times."),
    ("easy", "C", 'int x = 0;\nif (x)\n    printf("A");\nelse if (!x)\n    printf("B");\nelse\n    printf("C");', "B", "0 counts as false, and !0 is true."),
    ("medium", "C", 'int a = 12, b = 10;\nprintf("%d %d %d", a & b, a | b, a ^ b);', "8 14 6", "1100 and 1010 give 1000, 1110 and 0110."),
    ("hard", "C", 'int a = 0, b = 5;\nif (a && ++b)\n    printf("x");\nprintf("%d", b);', "5", "a is 0, so && does not look at ++b any more."),
    ("medium", "C", 'char c = \'A\';\nprintf("%c %d", c + 2, c + 2);', "C 67", "The same number is printed once as a letter and once as a number. A is 65."),
    ("medium", "C", 'struct point { int x, y; };\n---\nstruct point p = {2, 3}, q = p;\nq.x = 9;\nprintf("%d %d", p.x, q.x);', "2 9", "q = p makes a copy, so p does not change."),
    ("hard", "C", 'int i = 0, s = 0;\nwhile (i < 10) {\n    i++;\n    if (i % 2) continue;\n    if (i > 6) break;\n    s += i;\n}\nprintf("%d %d", s, i);', "12 8", "Only 2, 4 and 6 are added. At 8 the loop ends."),
    ("medium", "C", 'int x = 15;\nx >>= 2;\nprintf("%d ", x);\nx <<= 3;\nprintf("%d", x);', "3 24", "1111 becomes 11. Then three zeros are added at the end."),
    ("hard", "C", 'int a[] = {3, 1, 2}, i, j, t;\nfor (i = 0; i < 2; i++)\n    if (a[i] > a[i + 1]) {\n        t = a[i]; a[i] = a[i + 1]; a[i + 1] = t;\n    }\nfor (j = 0; j < 3; j++)\n    printf("%d ", a[j]);', "1 2 3", "One round of bubble sort is enough here: 3 moves to the end."),
    ("easy", "C", 'int m = 4;\nprintf("%s", m % 2 == 0 ? "even" : "odd");', "even", "The first text is taken if the test is true."),
    ("medium", "C", 'int f(int a, int b) {\n    return b == 0 ? 1 : a * f(a, b - 1);\n}\n---\nprintf("%d", f(3, 4));', "81", "The function multiplies 3 by itself 4 times."),
    ("hard", "C", 'int x = 3;\nint *p = &x, **q = &p;\n**q = 8;\n*p += 1;\nprintf("%d", x);', "9", "q points to p and p points to x. Both ways change x."),
    ("medium", "C", 'char s[] = "banana";\nint i, n = 0;\nfor (i = 0; s[i]; i++)\n    if (s[i] == \'a\') n++;\nprintf("%d %d", n, i);', "3 6", "The loop ends at the zero byte, so i is the length of the text."),
    ("medium", "C", 'int day = 2;\nswitch (day) {\n    case 1: printf("Mon ");\n    case 2: printf("Tue ");\n    case 3: printf("Wed "); break;\n    default: printf("End");\n}', "Tue Wed", "Without a break after case 2 the program also runs case 3."),
    ("easy", "Python", "x = [1, 2, 3, 4, 5]\nprint(x[1:4], x[-1], x[::-1][0])", "[2, 3, 4] 5 5", "A slice stops before its end. -1 is the last item."),
    ("medium", "Python", "a = [1, 2]\nb = a\nc = a[:]\nb.append(3)\nprint(a, c)", "[1, 2, 3] [1, 2]", "b is the same list as a. c is a copy."),
    ("medium", "Python", "words = 'to be or not to be'.split()\nprint(len(words), len(set(words)))", "6 4", "A set keeps each word once: to, be, or, not."),
    ("medium", "Python", "nums = [4, 7, 10, 13]\nprint([n * n for n in nums if n % 2 == 0])", "[16, 100]", "Only the even numbers are used."),
    ("easy", "Python", "s = 'Placement'\nprint(s[0], s[-4:], s.lower().count('e'))", "P ment 2", "The last four letters are ment, and e appears twice."),
    ("medium", "Python", "def f(n):\n    return n if n < 10 else n % 10 + f(n // 10)\nprint(f(4096))", "19", "The function adds the digits: 4 + 0 + 9 + 6."),
    ("hard", "Python", "x = 10\ndef show(x):\n    x += 5\n    return x\nprint(show(1), x)", "6 10", "The x inside the function is a different variable."),
    ("medium", "Python", "d = {}\nfor w in ['a', 'b', 'a']:\n    d[w] = d.get(w, 0) + 1\nprint(d)", "{'a': 2, 'b': 1}", "get gives 0 for a new word."),
    ("medium", "Python", "total = 0\nfor i in range(1, 6):\n    if i == 4:\n        break\n    total += i\nelse:\n    total = 100\nprint(total)", "6", "else after a loop runs only without a break."),
    ("hard", "Python", "a = [[0] * 2] * 2\na[0][0] = 1\nprint(a)", "[[1, 0], [1, 0]]", "Both rows are the same list, so the change is seen twice."),
    ("medium", "Python", "try:\n    n = int('12a')\nexcept ValueError:\n    n = -1\nfinally:\n    print('end')\nprint(n)", "end\n-1", "12a is not a number. finally always runs."),
    ("medium", "Python", "pairs = [('b', 2), ('a', 2), ('c', 1)]\nprint(sorted(pairs, key=lambda p: (-p[1], p[0])))", "[('a', 2), ('b', 2), ('c', 1)]", "The larger number comes first. Equal numbers are sorted by the letter."),
    ("easy", "Python", "print(7 // 2, 7 % 2, 2 ** 3, 7 / 2)", "3 1 8 3.5", "// drops the fraction, and / keeps it."),
    ("medium", "Python", "class A:\n    def hi(self):\n        return 'A'\nclass B(A):\n    def hi(self):\n        return super().hi() + 'B'\nprint(B().hi())", "AB", "super() calls the method of the parent class first."),
    ("medium", "C++", '#include <iostream>\nusing namespace std;\nclass A {\npublic:\n    A() { cout << "1"; }\n    ~A() { cout << "2"; }\n};\nint main() {\n    A a, b;\n    cout << "-";\n}', "11-22", "Both objects are made first. They are destroyed at the end of main."),
    ("hard", "C++", '#include <iostream>\nusing namespace std;\nstruct A { virtual void f() { cout << "A"; } void g() { cout << "a"; } };\nstruct B : A { void f() { cout << "B"; } void g() { cout << "b"; } };\nint main() {\n    B b;\n    A *p = &b;\n    p->f();\n    p->g();\n}', "Ba", "f is virtual, so the real object decides. g is not, so the type of the pointer decides."),
    ("medium", "C++", '#include <iostream>\n#include <map>\nusing namespace std;\nint main() {\n    map<string, int> m;\n    m["pen"] = 3;\n    m["ink"]++;\n    for (auto &x : m) cout << x.first << x.second << " ";\n}', "ink1 pen3", "A map is sorted by its keys. A new key starts with 0."),
    ("medium", "C++", '#include <iostream>\nusing namespace std;\nvoid add(int &a, int b) { a += b; b = 0; }\nint main() {\n    int x = 4, y = 6;\n    add(x, y);\n    cout << x << " " << y;\n}', "10 6", "x is passed by reference and changes. y is only a copy."),
]
