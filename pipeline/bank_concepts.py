r"""Concept questions for programming and core subjects. One short list gives many kinds of question.

## topic words            (a regular expression; the first group that fits is used)
= term = meaning          -> choose the term, choose the meaning, match, true/false, blanks, theory...
? question | right | wrong | wrong | wrong | reason        (\n starts a new line)
> title = step > step > step > step                        -> put the steps in order
! A vs B = the difference
"""
import random
import re

TEXT = r"""
## \bc\b(?![+#]| sharp)
= malloc() = a function that reserves memory at run time and leaves its content unset
= calloc() = a function that reserves memory for many items and sets every byte to zero
= realloc() = a function that changes the size of memory reserved earlier
= free() = a function that gives reserved memory back
= pointer = a variable that stores the address of another variable
= dangling pointer = a pointer to memory that was already freed
= structure = a type that groups members of different types, each with its own memory
= union = a type whose members all share the same memory
= static local variable = a variable that keeps its value between calls of its function
= extern = a keyword that says a variable is defined in another place
= header file = a file with declarations that other source files include
= macro = a name that the preprocessor replaces with text before compiling
= enum = a type that gives names to whole-number constants
= typedef = a keyword that gives an existing type a new name
= null character = the character '\0' that marks the end of a string
= segmentation fault = a crash caused by using memory the program may not touch
? What does this C code print?\nint a = 5;\nprintf("%d %d", a / 2, a % 2); | 2 1 | 2.5 1 | 2 0 | 3 1 | Dividing two ints drops the fraction, and % gives the remainder.
? What does this C code print?\nint x = 5;\nint y = x++;\nprintf("%d %d", x, y); | 6 5 | 6 6 | 5 6 | 5 5 | x++ gives the old value first and then adds 1.
? What does this C code print?\nint a[] = {10, 20, 30};\nint *p = a;\nprintf("%d", *(p + 1)); | 20 | 10 | 11 | 30 | p + 1 points to the second item.
? What does this C code print?\nchar s[] = "abc";\nprintf("%d %d", (int)sizeof(s), (int)strlen(s)); | 4 3 | 3 3 | 3 4 | 4 4 | sizeof counts the null character. strlen does not.
? What does this C code print?\nvoid change(int n) { n = 9; }\nint main(void) {\n    int n = 1;\n    change(n);\n    printf("%d", n);\n} | 1 | 9 | 0 | It does not compile | C passes a copy of n, so the original stays 1.
? What does this C code print?\nint i;\nfor (i = 0; i < 3; i++);\nprintf("%d", i); | 3 | 012 | 0 | 2 | The semicolon ends the loop, so printf runs once, after i becomes 3.
? What does this C code print?\nint x = 2;\nswitch (x) {\n    case 2: printf("A");\n    case 3: printf("B"); break;\n    default: printf("C");\n} | AB | A | ABC | B | Case 2 has no break, so case 3 runs too.
? What does this C code print?\n#define SQ(x) x * x\nprintf("%d", SQ(2 + 1)); | 5 | 9 | 6 | 4 | The macro becomes 2 + 1 * 2 + 1. It needs brackets around x.
? Find the mistake.\nint *p = malloc(sizeof(int));\nfree(p);\n*p = 5; | The memory is used after it was freed | malloc needs two arguments | free needs a size | p must be a char pointer | After free(), the memory no longer belongs to the program.
? Find the mistake.\nchar s[3] = "";\nstrcpy(s, "abc"); | The array has no room for the null character | strcpy cannot copy text | s must be an int array | The string needs single quotes | "abc" needs 4 bytes, but s has only 3.
? A function must change a variable of its caller. What should you pass? | The address of the variable | A copy of the variable | The name of the variable as text | The size of the variable | With the address, the function can write to the original variable.
? You do not know how many numbers the user will enter until the program runs. What is the best choice? | Reserve memory with malloc() | Use a #define constant | Use a register variable | Use a union | malloc() can reserve a size that is known only at run time.
? Which one is NOT a valid name for a C variable? | 2total | _total | total2 | Total | A name cannot start with a digit.
? A program calls malloc() in a loop but never free(). What happens over time? | It uses more and more memory | It frees the memory after each turn | It does not compile | The variables become static | Memory that is never freed is a memory leak.
? Which loop always runs its body at least once? | do while | while | for | None of them | do while checks the condition after the body.
? What is the difference between = and == in C? | = stores a value, == compares two values | = compares, == stores | Both compare | Both store a value | if (x = 5) stores 5, which is a common mistake.
> Order the stages that turn C source code into a program = Preprocessing > Compiling > Assembling > Linking
> Order the steps for using memory safely in C = Call malloc() > Check that the result is not NULL > Use the memory > Call free()
! structure vs union = A structure gives each member its own memory. In a union all members share one place, so only one value is held at a time.
! malloc() vs calloc() = malloc() takes one size and leaves the memory unset. calloc() takes a count and a size, and sets all bytes to zero.
! array vs pointer = An array is a fixed block of items. A pointer is a variable with an address, and it can be changed to point somewhere else.

## c\+\+|\bcpp\b
= constructor = a special function that runs when an object is made
= destructor = a special function that runs when an object is destroyed
= virtual function = a member function whose version is chosen at run time from the real type of the object
= pure virtual function = a virtual function declared with = 0 that derived classes must write
= reference = another name for an existing variable
= template = a pattern from which the compiler makes functions or classes for different types
= friend function = a function outside a class that may use its private members
= operator overloading = giving an operator such as + a meaning for your own class
= namespace = a named area that keeps equal names apart
= smart pointer = an object that frees the memory it owns by itself
= vector = an STL container that works like an array that can grow
= map = an STL container that keeps key and value pairs sorted by key
? A base class pointer deletes a derived object. What does the base class need? | A virtual destructor | A static constructor | A friend function | A private destructor | Without it, the derived part may not be cleaned up.
? What does this C++ code print?\nint a = 1;\nint &b = a;\nb = 7;\ncout << a; | 7 | 1 | 8 | It does not compile | b is another name for a.
? What does this C++ code print?\nvector<int> v = {4, 5};\nv.push_back(6);\ncout << v.size() << v.back(); | 36 | 26 | 35 | 25 | The vector now holds 3 items and the last one is 6.
? Which member access is the default in a C++ class? | private | public | protected | friend | In a struct the default is public.
? You need fast lookup by key and do not care about order. Which container fits best? | unordered_map | vector | list | stack | It uses hashing, so a lookup takes O(1) time on average.
? Which one can NOT be overloaded in C++? | The :: operator | The + operator | The == operator | The [] operator | The scope operator :: is fixed by the language.
> Order what happens to a derived object, from start to end = Base constructor > Derived constructor > Derived destructor > Base destructor
! reference vs pointer = A reference must be set when it is made and always names the same variable. A pointer can be empty and can change.
! new vs malloc() = new also runs the constructor and returns the right type. malloc() only reserves bytes.

## c#|c sharp|\.net
= CLR = the part of .NET that runs the program and manages its memory
= garbage collector = the part that frees objects nobody uses any more
= property = a class member that reads like a field but uses get and set code
= delegate = a type that holds a reference to a method
= LINQ = a way to write queries over collections inside the language
= boxing = putting a value type inside an object
= interface = a list of members that a class promises to provide
= sealed class = a class that cannot be inherited
= namespace = a named area that groups types
= async method = a method that can wait for slow work without blocking its thread
? Which keyword lets a derived class replace a virtual method? | override | new | sealed | static | override replaces a virtual or abstract method of the base class.
? What does this C# code print?\nstring a = "hi";\na.Replace("h", "b");\nConsole.Write(a); | hi | bi | bhi | Nothing | Strings never change. Replace() returns a new string.
? A file must be closed even if an error happens. What is the shortest safe way? | A using statement | A lock statement | A goto statement | A yield statement | using calls Dispose() at the end in every case.
? Which one is a value type? | struct | class | string | array | A struct variable holds the data itself.
> Order the way from C# source to a running program = Write C# source > Compile to IL > JIT makes machine code > The processor runs it
! struct vs class = A struct is a value type and is copied. A class is a reference type, so two variables can share one object.
! ref vs out = ref needs a value before the call. out must be given a value inside the method.

## \bjava\b
= JVM = the machine in software that runs bytecode
= bytecode = the code in a .class file that javac makes
= garbage collector = the part that frees objects nobody can reach
= final class = a class that cannot be extended
= abstract class = a class that cannot be used to make objects directly
= interface = a type that lists methods a class promises to write
= checked exception = an error that the compiler forces you to catch or declare
= ArrayList = a list backed by an array that grows
= HashMap = a collection that finds values by the hash of their key
= HashSet = a collection that never keeps the same item twice
= synchronized = a keyword that lets only one thread at a time into a block for one lock
= String pool = a place where equal string literals are shared
? What does this Java code print?\nString a = new String("hi");\nString b = new String("hi");\nSystem.out.print((a == b) + " " + a.equals(b)); | false true | true true | true false | false false | == compares references. equals() compares the text.
? What does this Java code print?\nString s = "ab";\ns.concat("c");\nSystem.out.print(s); | ab | abc | c | null | A String never changes, and the new string was not stored.
? What does this Java code print?\nSystem.out.print(1 + 2 + "3" + 4 + 5); | 3345 | 12345 | 15 | 339 | Numbers are added until the first string. After that, everything is joined.
? What does this Java code print?\ntry {\n    System.out.print("A");\n    int x = 1 / 0;\n    System.out.print("B");\n} catch (ArithmeticException e) {\n    System.out.print("C");\n} finally {\n    System.out.print("D");\n} | ACD | ABCD | AC | AD | The error skips B, catch prints C, and finally always runs.
? Many threads add to one counter and some additions get lost. What fixes it? | Use AtomicInteger or synchronized | Make the counter final | Call System.gc() | Use a longer variable name | The read, add and write steps must happen as one.
? You often insert at both ends of a list. Which class fits best? | ArrayDeque | TreeMap | String | HashSet | ArrayDeque adds and removes at both ends in O(1) on average.
? How do you start a new thread so that run() works in parallel? | Call start() | Call run() | Call wait() | Call join() | Calling run() directly runs it in the same thread.
? Which one is NOT possible in Java? | A class that extends two classes | A class that implements two interfaces | An interface that extends two interfaces | An abstract class with a constructor | Java allows only one parent class.
> Order the way from Java source to a running program = Write the .java file > javac makes the .class file > The class loader loads it > The JVM runs it
! ArrayList vs LinkedList = ArrayList reads any index quickly. LinkedList is quick to change at its ends but slow to read by index.
! abstract class vs interface = A class can extend one abstract class, which may keep state. It can implement many interfaces.
! String vs StringBuilder = A String never changes. A StringBuilder can be changed, so it is faster for many joins.

## \bpython\b
= list = an ordered collection that can be changed
= tuple = an ordered collection that cannot be changed
= dictionary = a collection of key and value pairs
= set = a collection without order and without repeats
= decorator = a function that takes a function and returns a changed one
= generator = a function that gives values one at a time with yield
= lambda = a small function without a name
= list comprehension = a short way to build a list from a loop in one line
= *args = a parameter that collects extra positional arguments in a tuple
= **kwargs = a parameter that collects extra named arguments in a dictionary
= module = a .py file whose names can be imported
= virtual environment = a separate folder of packages for one project
? You need many "is x in it?" checks on a large collection. What should you use? | set | list | tuple | str | A set finds an item in O(1) time on average.
? Which one can NOT be a dictionary key? | A list | A tuple of numbers | A string | An int | Keys must be hashable, and a list can change.
? A function has the default parameter items=[]. What goes wrong? | All calls share the same list | The list is always empty | It does not run | The list becomes a tuple | The default is made only once, when the function is defined.
? You read a very large file line by line. Why is a generator better than a list? | It holds only one line in memory at a time | It sorts the lines | It makes the file smaller | It reads the file backwards | Values are made only when they are needed.
? Which statement closes a file even if an error happens? | with open(...) as f | f = open(...) | import f | del f | with closes the file at the end of the block in every case.
> Order the parts of a full error-handling block = try > except > else > finally
! list vs tuple = A list can be changed. A tuple cannot, so it can be a dictionary key when its items are hashable.
! is vs == = is checks whether two names point to the same object. == checks whether the values are equal.
! shallow copy vs deep copy = A shallow copy shares the inner objects. A deep copy copies them too.

## \bsql\b|database|dbms|\bacid\b|relational|normali[sz]
= primary key = the column or columns that identify each row
= foreign key = a column that points to a key in another table
= candidate key = a smallest set of columns that could identify each row
= INNER JOIN = a join that keeps only rows with a match in both tables
= LEFT JOIN = a join that keeps all rows of the first table, even without a match
= GROUP BY = a clause that collects rows with equal values into one row each
= HAVING = a clause that filters groups
= index = an extra structure that makes finding rows faster
= view = a saved query that is used like a table
= atomicity = the rule that a transaction happens completely or not at all
= isolation = the rule that transactions running together do not disturb each other
= durability = the rule that saved changes survive a crash
? A table has 3 customers. Only 2 of them have orders, one order each. How many rows does customers LEFT JOIN orders give? | 3 | 2 | 6 | 1 | The customer without an order is kept, with NULL values.
? You want only departments with more than 5 employees. Where does COUNT(*) > 5 go? | In HAVING | In WHERE | In ORDER BY | In SELECT only | WHERE filters rows before the groups are made.
? A table has many inserts and few reads. What is the cost of adding many indexes? | Each insert becomes slower | Reads become impossible | Rows are deleted | The primary key is lost | Every index must be updated for each new row.
? A student table repeats the department's phone number in each row. What can go wrong? | Changing it in one row leaves wrong copies in others | Students cannot be counted | The table cannot have a key | The query cannot be sorted | Repeated data causes update problems. Normalization removes it.
? Which command removes all rows but keeps the table? | TRUNCATE | DROP | ALTER | REVOKE | DROP removes the table itself.
? Money leaves account A, and then the server crashes before it reaches account B. Which rule saves you? | Atomicity | Isolation | Indexing | Grouping | The half-done transaction is rolled back.
> Order the clauses as the database works through them = FROM > WHERE > GROUP BY > HAVING > SELECT
> Order the normal forms from the weakest rule to the strictest = 1NF > 2NF > 3NF > BCNF
! WHERE vs HAVING = WHERE filters rows before grouping. HAVING filters groups after grouping.
! primary key vs unique key = A table has one primary key, and it cannot be NULL. It can have many unique keys.
! DELETE vs TRUNCATE = DELETE removes chosen rows one by one. TRUNCATE removes all rows quickly.

## operating system|\bos\b|process sched|cpu sched|deadlock|virtual memory|paging|semaphore|threads?\b
= process = a running program with its own memory
= thread = a path of work inside a process that shares its memory
= context switch = saving the state of one task and loading that of another
= semaphore = a counter that controls how many tasks may use a resource
= mutex = a lock that only one thread can hold at a time
= deadlock = a state where tasks wait for each other forever
= starvation = a state where one task waits very long because others always go first
= page fault = an event when a needed page is not in main memory
= thrashing = a state where the system spends most time moving pages instead of working
= virtual memory = a method that lets programs use more memory than the machine really has
= critical section = the part of a program that uses shared data
= race condition = a bug where the result depends on which task runs first
? Which one is NOT needed for a deadlock? | Preemption of resources | Mutual exclusion | Hold and wait | Circular wait | A deadlock needs NO preemption: resources cannot be taken away.
? All programs always take locks in the same order. Which deadlock condition can no longer happen? | Circular wait | Mutual exclusion | Hold and wait | Starvation | A fixed order makes a circle impossible.
? Short jobs wait behind one very long job. Which scheduling method causes this? | First Come First Served | Round Robin | Shortest Job First | Priority with aging | This is called the convoy effect.
? The time slice of Round Robin is made extremely small. What happens? | Most time is lost in context switches | It becomes First Come First Served | Deadlocks disappear | Memory gets larger | Each switch costs time in which no job works.
? A semaphore starts at 3 and four tasks call wait(). What happens to the fourth? | It is blocked | It runs at once | It ends with an error | It resets the counter | The counter is already 0, so it must wait.
? Paging removes one kind of wasted memory. Which one? | External fragmentation | Internal fragmentation | Cache misses | Stack overflow | All frames have the same size, so any free frame fits.
> Order the usual states of a process = New > Ready > Running > Terminated
> Order what happens on a page fault = The needed page is missing > The system finds a free frame > The page is read from disk > The instruction starts again
! process vs thread = A process has its own memory. Threads of one process share memory, so they are cheaper to switch.
! paging vs segmentation = Pages have a fixed size. Segments have different sizes that follow the parts of the program.
! mutex vs semaphore = A mutex lets one thread in, and that thread must unlock it. A semaphore can let several in.

## (?<!neural )network|\bosi\b|\btcp\b|\budp\b|\bip\b|subnet|\bdns\b|\bhttps?\b
= IP address = a number that identifies a device on a network
= MAC address = a hardware address used inside a local network
= DNS = the system that turns names into IP addresses
= DHCP = a protocol that gives devices their IP address by itself
= ARP = a protocol that finds the MAC address for an IP address
= TCP = a transport protocol that delivers data in order and sends lost parts again
= UDP = a transport protocol that sends data without a connection or a promise
= router = a device that connects different networks
= switch = a device that connects devices inside one local network
= port number = a number that tells which program on a device gets the data
= subnet mask = a value that shows which bits of an address are the network part
= TLS = the protocol that encrypts HTTPS traffic
? A live video call loses a few packets. Why is UDP still a good choice? | A late packet is useless, so speed matters more | UDP sends lost packets again | UDP encrypts the call | UDP puts packets in order | Waiting for lost data would delay the call.
? A website opens by its IP address but not by its name. What is most likely broken? | DNS | The web server | The cable | The browser's cache size | DNS turns the name into an address.
? On which OSI layer do routers mainly work? | Network | Transport | Session | Physical | Routers use IP addresses, which belong to the network layer.
? Which HTTP status code means that the page was not found? | 404 | 200 | 301 | 500 | Codes that start with 4 mean a problem with the request.
? Which port does HTTPS use by default? | 443 | 80 | 21 | 25 | Port 80 is for plain HTTP.
? Which one is a private IPv4 address? | 192.168.1.5 | 8.8.8.8 | 1.1.1.1 | 172.15.0.1 | The private ranges are 10.x.x.x, 172.16 to 172.31 and 192.168.x.x.
> Order the TCP handshake and what follows = SYN > SYN-ACK > ACK > Data
> Order these OSI layers from the bottom up = Physical > Data link > Network > Transport
> Order what happens when you open an HTTPS page = DNS lookup > TCP connection > TLS handshake > HTTP request
! TCP vs UDP = TCP makes a connection and delivers everything in order. UDP just sends, so it is faster but can lose data.
! switch vs router = A switch joins devices in one network by MAC address. A router joins networks by IP address.
! HTTP vs HTTPS = HTTPS is HTTP inside TLS, so the data is encrypted and the server proves who it is.

## \boops?\b|object.oriented|encapsulation|inheritance|polymorphism|abstraction|solid principle
= class = a plan that describes the data and methods of objects
= object = one thing made from a class, with its own values
= encapsulation = keeping data and its methods together and limiting outside access
= inheritance = getting the members of an existing class
= polymorphism = one call that behaves differently for different types
= abstraction = showing what a thing does and hiding how it works
= overloading = methods with the same name but different parameters
= overriding = writing a new version of a method that came from the parent class
= constructor = the method that sets up a new object
= composition = building a class out of objects of other classes
= Single Responsibility Principle = the rule that a class should have only one reason to change
= Liskov Substitution Principle = the rule that a child object must work wherever its parent type is expected
? A bank account hides its balance and only allows deposit() and withdraw(). Which idea is this? | Encapsulation | Inheritance | Overloading | Recursion | Outside code cannot change the data directly.
? A Car needs an Engine. Which design fits best? | Car has an Engine (composition) | Car extends Engine | Engine extends Car | Car overloads Engine | A car is not an engine, so inheritance does not fit.
? shape.draw() draws a circle or a square, depending on the object. Which idea is this? | Polymorphism | Encapsulation | Composition | Overloading | The real type of the object decides which method runs.
? A new payment type forces you to edit a long if-else chain. Which principle is broken? | Open/Closed | Liskov Substitution | Interface Segregation | Single Object | Code should be open for new parts but closed for changes.
? Which one is NOT a reason to use an abstract class? | To make objects of it directly | To share code between children | To force children to write a method | To give a common type | You cannot make an object of an abstract class.
? Two methods are print(int) and print(String) in one class. What is this? | Overloading | Overriding | Inheritance | Abstraction | The name is the same and the parameters differ.
> Order what usually happens to an object = The class is written > The constructor makes the object > Methods are called on it > The object is destroyed
! overloading vs overriding = Overloading: same name, different parameters, often in one class. Overriding: a child replaces its parent's method.
! abstraction vs encapsulation = Abstraction decides what to show. Encapsulation protects the data and hides it inside the class.
! inheritance vs composition = Inheritance means "is a". Composition means "has a", and it is easier to change later.

## data structure|\barrays?\b|linked list|\bstack\b|\bqueue\b|\bhash|\btree|\bheap\b|graph (?:data|theory)|\btrie\b
= array = items of one type in neighbouring memory places
= linked list = nodes where each one stores a value and a link to the next
= stack = a structure where the last item added leaves first
= queue = a structure where the first item added leaves first
= hash table = a structure that finds a value from its key with a hash function
= collision = an event when two keys get the same place in a hash table
= binary search tree = a tree with smaller keys on the left and larger keys on the right
= min heap = a tree where every parent is not larger than its children
= trie = a tree that stores words letter by letter
= graph = a set of points joined by edges
= leaf = a tree node without children
= adjacency list = a list of the neighbours of each point
? A text editor needs Undo. Which structure fits best? | Stack | Queue | Graph | Trie | The last change must be undone first.
? A printer serves jobs in the order they arrive. Which structure fits best? | Queue | Stack | Binary search tree | Trie | First in, first out.
? A phone suggests words while you type. Which structure fits best? | Trie | Queue | Stack | Min heap | Words with the same start share one path.
? Sorted numbers are put one by one into a plain binary search tree. What happens? | The tree becomes as deep as a list | The tree stays balanced | Values get lost | It becomes a heap | Every new key goes to the right, so a search needs O(n) steps.
? Which one can a singly linked list NOT do quickly? | Read the item in the middle | Add an item at the front | Remove the first item | Add after a known node | It must walk from the start to reach the middle.
? You always need the smallest item next, while new items keep coming. Which structure fits best? | Min heap | Stack | Array without order | Adjacency list | It adds and removes in O(log n) time.
> Order the steps for adding a node at the front of a linked list = Make a new node > Store the value in it > Link it to the old first node > Make it the first node
> Order these from the fastest search to the slowest, on average for many items = Hash table > Balanced binary search tree > Unsorted linked list
! array vs linked list = An array reads any index at once but is slow to insert in. A linked list inserts quickly but must be walked.
! stack vs queue = A stack removes the newest item. A queue removes the oldest item.
! tree vs graph = A tree has no cycles and has one path between two nodes. A graph can have cycles and many paths.

## algorithm|binary search|sorting|recursion|dynamic programming|greedy|backtracking|breadth first|depth first|time complexity
= recursion = solving a problem with a function that calls itself
= base case = the case where a recursive function stops calling itself
= dynamic programming = storing answers of smaller problems so they are solved only once
= greedy algorithm = a method that takes the best-looking choice at each step
= backtracking = trying a choice and undoing it when it cannot work
= divide and conquer = splitting a problem into parts, solving them and joining the answers
= stable sort = a sort that keeps equal items in their old order
= in-place sort = a sort that needs almost no extra memory
= breadth first search = a graph walk that visits near nodes before far ones
= depth first search = a graph walk that follows one path to its end before going back
= merge sort = a sort that splits the list in half and joins sorted halves
= quicksort = a sort that places items around a chosen pivot
? You must search one unsorted list once. What is the best plan? | Linear search | Sort it and then use binary search | Binary search directly | Build a heap | Sorting costs O(n log n), which is more than one O(n) walk.
? A recursive function has no base case. What happens? | The call stack overflows | It returns 0 | It becomes a loop | It runs faster | The calls never stop, so the stack memory runs out.
? You need the path with the fewest edges in a graph without weights. What do you use? | Breadth first search | Depth first search | Binary search | Quicksort | It reaches nodes in order of their distance.
? Coins are 1, 3 and 4. The greedy method pays 6 with 4 + 1 + 1. What does this show? | Greedy does not always give the best answer | Greedy is always best | The coins are not sorted | 6 cannot be paid | 3 + 3 needs only two coins.
? Which sort is a good choice for a list that is almost sorted? | Insertion sort | Selection sort | Heap sort | Random order sort | It needs close to O(n) steps, because few items must move.
? What makes plain recursive Fibonacci slow? | It solves the same small problems again and again | It uses too few calls | It sorts the numbers | It has no base case | Storing the answers brings it down to O(n).
> Order these growth rates from slow to fast growing = O(1) > O(log n) > O(n) > O(n²)
> Order the steps of one round of binary search = Find the middle item > Compare it with the target > Drop the half that cannot hold it > Repeat with the other half
! merge sort vs quicksort = Merge sort always needs O(n log n) time but extra memory. Quicksort is often faster but O(n²) in the worst case.
! breadth first vs depth first search = Breadth first uses a queue and goes level by level. Depth first uses a stack and goes deep first.
! greedy vs dynamic programming = Greedy never changes a choice. Dynamic programming compares all choices through smaller answers.

## \bohm|kirchhoff|transformer|diode|op-?amp|operational amp|logic gate|electric
= resistance = how strongly a part opposes current, measured in ohms
= voltage = the push between two points that drives current
= current = the flow of charge, measured in amperes
= Kirchhoff's current law = the rule that current into a node equals current out of it
= Kirchhoff's voltage law = the rule that voltages around a closed loop add up to zero
= diode = a part that lets current flow mainly in one direction
= rectifier = a circuit that turns AC into DC
= transformer = a device that changes AC voltage with two coils
= NAND gate = a gate whose output is 0 only when all inputs are 1
= XOR gate = a gate with two inputs whose output is 1 only when they differ
= operational amplifier = a part that amplifies the difference between its two inputs
= Zener diode = a diode made to work in reverse breakdown to keep a voltage steady
? A transformer is connected to a battery with steady DC. What is the steady output voltage? | Zero | The same as the input | Double the input | Half the input | A steady current makes no changing magnetic field.
? One of several lamps in series burns out. What happens? | All lamps go off | The others get brighter | Nothing changes | Only its neighbour goes off | A series circuit has only one path.
? Which gate can build every other gate by itself? | NAND | AND | OR | XOR | NAND is a universal gate. NOR is the other one.
? The voltage across a fixed resistor is doubled. What happens to its power? | It becomes 4 times as large | It doubles | It stays the same | It halves | P = V² / R.
? Which one does NOT obey Ohm's law? | A diode | A copper wire at constant temperature | A carbon resistor at constant temperature | A manganin wire | The current through a diode does not grow in a straight line.
> Order the parts of a simple DC power supply from the wall socket on = Transformer > Rectifier > Filter capacitor > Voltage regulator
! series vs parallel circuit = In series the current is the same everywhere. In parallel the voltage is the same across each branch.
! AC vs DC = AC changes its direction again and again. DC always flows one way.
"""


def read_groups():
    """[(topic words, {"=": [(term, meaning)], "?": [line], ">": [(title, steps)], "!": [(pair, difference)]})]"""
    groups = []
    for line in filter(None, TEXT.splitlines()):
        kind, rest = line.split(" ", 1)
        if kind == "##":
            groups.append((rest, {"=": [], "?": [], ">": [], "!": []}))
        elif kind == "?":
            groups[-1][1]["?"].append(rest.replace(r"\n", "\n"))
        else:
            # The last " = " splits; terms like "is vs ==" hold their own signs.
            left, right = re.split(r" = (?!0)", rest, maxsplit=1)
            groups[-1][1][kind].append((left, right.split(" > ") if kind == ">" else right))
    return groups


GROUPS = read_groups()


def find(topic):
    """The first group that fits. Lines about the topic itself come first, the rest in random order."""
    group = next((g for words, g in GROUPS if re.search(words, topic)), None)
    if not group:
        return None
    words = [w[:5] for w in re.findall(r"[a-z]{4,}", topic) if w not in ("java", "python", "data", "structure", "program", "programming", "language")]
    near = lambda item: not any(w in str(item).lower() for w in words)
    return {kind: sorted(random.sample(items, len(items)), key=near) for kind, items in group.items()}


def _options(question, right, wrong, why, why_not):
    options = random.sample([right, *wrong], 4)
    return {"question": question, "options": options, "correct_index": options.index(right),
            "option_reasons": [why if o == right else why_not(o) for o in options]}


def _others(pairs, term, count):
    return random.sample([p for p in pairs if p[0] != term], count)


def _capital(text):
    return text[0].upper() + text[1:]


def _term(pairs):
    for term, meaning in pairs:
        others = dict(_others(pairs, term, 3))
        yield _options(f"What do we call this: {meaning}?", term, list(others), f"{term}: {meaning}.",
                       lambda o: f"This means {others[o]}.") | {"difficulty": "easy"}


def _meaning(pairs):
    for term, meaning in pairs:
        others = {_capital(m): t for t, m in _others(pairs, term, 3)}
        yield _options(f"Choose the best description of “{term}”.", _capital(meaning), list(others), f"{term}: {meaning}.",
                       lambda o: f"This describes {others[o]}.") | {"difficulty": "easy"}


def _match(pairs):
    for i in range(0, len(pairs) - 2, 3):
        three = pairs[i:i + 3]
        right_side = random.sample(three, 3)
        places = ["PQR"[right_side.index(pair)] for pair in three]
        write = lambda order: ", ".join(f"{n}-{letter}" for n, letter in enumerate(order, 1))
        wrong = [write(order) for order in ("PQR", "PRQ", "QPR", "QRP", "RPQ", "RQP") if list(order) != places]
        lines = [*(f"{n}. {t}" for n, (t, _) in enumerate(three, 1)), *(f"{l}. {_capital(m)}" for l, (_, m) in zip("PQR", right_side))]
        why = "\n".join(f"{t}: {m}." for t, m in three)
        yield _options("Match each term with its meaning.\n" + "\n".join(lines), write(places), random.sample(wrong, 3),
                       why, lambda o: f"The right match is {write(places)}.") | {"difficulty": "medium"}


def _wrong_pair(pairs):
    for i in range(0, len(pairs) - 3, 4):
        four = pairs[i:i + 4]
        other = _others([p for p in pairs if p not in four] or pairs, four[0][0], 1)[0]
        show = lambda t, m: f"{t}: {m}"
        yield _options("Three of these pairs are correct. Which pair is wrong?\n(" + ", ".join(sorted(t for t, _ in four)) + ")",
                       show(four[0][0], other[1]), [show(*p) for p in four[1:]],
                       f"This describes {other[0]}. {four[0][0]}: {four[0][1]}.", lambda o: "This pair is correct.") | {"difficulty": "medium"}


def _statements(pairs):
    names = ["Only statement 1 is true", "Only statement 2 is true", "Both statements are true", "Both statements are false"]
    for i in range(0, len(pairs) - 1, 2):
        lines, truth, why = [], [], []
        for number, (term, meaning) in enumerate(pairs[i:i + 2], 1):
            true = random.random() < .5
            said = meaning if true else _others(pairs, term, 1)[0][1]
            lines.append(f"Statement {number}: “{term}” means {said}.")
            truth.append(true)
            why.append(f"{term}: {meaning}.")
        right = {(True, False): 0, (False, True): 1, (True, True): 2, (False, False): 3}[tuple(truth)]
        yield {"question": "Read both statements.\n" + "\n".join(lines), "options": names, "correct_index": right, "difficulty": "medium",
               "option_reasons": [" ".join(why) if n == right else f"The right choice is: {names[right]}." for n in range(4)]}


def _order(items):
    for title, steps in items:
        mixed = random.sample(steps, len(steps))
        letters = [chr(65 + mixed.index(s)) for s in steps]
        right, wrong = " → ".join(letters), set()
        while len(wrong) < 3:
            other = " → ".join(random.sample(letters, len(letters)))
            if other != right:
                wrong.add(other)
        yield _options(title + ".\n" + "\n".join(f"{chr(65 + i)}. {s}" for i, s in enumerate(mixed)), right, sorted(wrong),
                       "The right order: " + " → ".join(steps), lambda o: f"The right order is {right}.") | {"difficulty": "medium"}


def _true(pairs):
    for term, meaning in pairs:
        yield {"question": f"“{term}” means {meaning}.", "correct": True, "explanation": "This is the right meaning.", "difficulty": "easy"}


def _false(pairs):
    for term, meaning in random.sample(pairs, len(pairs)):
        other = _others(pairs, term, 1)[0]
        yield {"question": f"“{term}” means {other[1]}.", "correct": False, "explanation": f"This describes {other[0]}. {term}: {meaning}.", "difficulty": "easy"}


def _blanks(pairs):
    for term, meaning in pairs:
        yield {"question": f"____ is the name for {meaning}.", "answer": term, "accepted": [term.replace("()", "")] if "()" in term else [],
               "explanation": f"{term}: {meaning}.", "difficulty": "easy"}


def _what(pairs):
    for term, meaning in pairs:
        yield {"question": f"In your own words, what is “{term}”?", "answer": f"{term}: {meaning}.", "difficulty": "easy"}


def _difference(items):
    for pair, text in items:
        yield {"question": f"What is the difference: {pair}?", "answer": text, "difficulty": "medium"}


def _why(lines):
    """Scenario questions without the options: the student must find and explain the answer."""
    for line in lines:
        question, right, *_, reason = [part.strip() for part in line.split("|")]
        if "NOT" not in question and not re.search(r"\bWhich (?:one|loop|sort|command|gate|member)\b", question):
            yield {"question": f"Answer and explain why.\n{question}", "answer": f"{right}. {reason}", "difficulty": "medium"}


def _interview(items, pairs):
    follow = [{"question": f"What is “{t}”?", "answer": f"{t}: {m}."} for t, m in pairs]
    for pair, text in items:
        first, second = pair.split(" vs ")
        yield {"question": f"An interviewer asks you to compare {first} and {second}. What do you say?", "answer": text,
               "follow_ups": random.sample(follow, 2), "difficulty": "medium"}


def make(topic, section, choice):
    """One generator for each kind of question. choice turns a "?" line into an MCQ."""
    group = find(topic)
    if not group:
        return []
    pairs = group["="]
    if section == "mcq":
        # "?" is listed twice: scenario and code questions should come up most often.
        real = map(choice, group["?"])
        # Each kind starts at another place in the list, so one test does not ask about the same term again and again.
        start = lambda i: pairs[i:] + pairs[:i]
        return [real, _term(pairs), real, _match(start(1)), _order(group[">"]), _statements(start(4)), _wrong_pair(start(6)), _meaning(start(9))]
    return {"theory": [_difference(group["!"]), _why(group["?"]), _what(pairs)], "truefalse": [_true(pairs), _false(pairs)],
            "blanks": [_blanks(pairs)], "interview": [_interview(group["!"], pairs)]}.get(section, [])
