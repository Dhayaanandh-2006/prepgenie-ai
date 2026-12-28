"""More questions for the interview, by subject. Each line: question | what a good answer contains."""

NAMES = {"dsa": "Data structures and algorithms", "dbms": "Databases and SQL", "os": "Operating systems", "networks": "Computer networks", "oop": "Object oriented programming", "python": "Python", "java": "Java", "c": "C and C++", "web": "Web development", "electronics": "Electronics and embedded"}

_LINES = {
"dsa": """
When would you use a tree instead of an array? | A tree fits data with levels or data that must stay sorted while it changes. A balanced search tree finds, inserts and deletes in O(log n) time, while a sorted array must move elements when something is inserted.
What is the difference between breadth first search and depth first search? | Breadth first search visits the neighbours level by level with a queue and finds the shortest path in an unweighted graph. Depth first search goes as deep as possible with a stack or recursion, for example to find cycles.
What does Big O notation tell you? | It tells how the time or memory of an algorithm grows with the size of the input, usually for the worst case. Constants are ignored. For example one loop over n elements is O(n), and two nested loops are O(n squared).
How would you check if a text is a palindrome? | Use two pointers, one at the start and one at the end. Compare the letters and move both to the middle. If two letters differ, it is no palindrome. It takes O(n) time and constant memory.
What is dynamic programming? | Solve small overlapping problems once and save their results, so that they are not calculated again. It needs overlapping subproblems and optimal substructure. For example Fibonacci with saved values takes O(n) instead of exponential time.
What is a heap, and where is it used? | A complete binary tree in which each parent is smaller or bigger than its children. The top element is read in constant time, insert and delete take O(log n). It is used for priority queues, heap sort and scheduling.
How do you reverse a linked list? | Walk through the list with three pointers: previous, current and next. Save the next node, turn the pointer of the current node to the previous node, and move on. It takes O(n) time and constant memory.""",
"dbms": """
What is an index in a database? | A separate sorted structure, mostly a B tree, that finds rows without reading the whole table. It makes select queries faster, but insert and update slower, and it needs space.
What is the difference between WHERE and HAVING? | WHERE filters rows before they are grouped. HAVING filters the groups after GROUP BY and can use aggregate functions such as COUNT or SUM.
What is the difference between DELETE, TRUNCATE and DROP? | DELETE removes chosen rows and can have a WHERE. TRUNCATE removes all rows quickly but keeps the table. DROP removes the whole table with its structure.
How do you find the second highest salary with SQL? | Take the maximum of the salaries that are smaller than the maximum, or sort distinct salaries in descending order with LIMIT 1 OFFSET 1, or use DENSE_RANK. Think about equal salaries.
When would you choose a NoSQL database? | When the data has no fixed structure, is very large, or must be spread over many servers, for example chats or logs. A relational database is better for fixed tables, joins and strict transactions.
What is a view? | A saved query that is used like a table. It stores no data itself, hides columns that a user should not see, and makes long queries simpler to use.
What is the difference between UNION and UNION ALL? | Both put the results of two queries below each other. UNION removes duplicate rows and is therefore slower. UNION ALL keeps all rows. The columns must match in number and type.""",
"os": """
What is the difference between paging and segmentation? | Paging divides memory into blocks of a fixed size and causes internal fragmentation. Segmentation divides it into logical parts with different sizes, such as code and stack, and causes external fragmentation.
How does round robin scheduling work? | Each process gets the processor for a short fixed time slice and then goes to the end of the queue. It is fair and answers quickly. A very small slice wastes time with context switches.
What is a semaphore? | A counter that controls how many processes may use a resource. Wait makes it smaller and may block, signal makes it bigger. A binary semaphore allows only one process, like a lock.
What is a context switch? | The system saves the state of the running process, such as registers and program counter, and loads the state of the next one. It takes time in which no useful work is done.
What is a race condition? | Two threads use shared data at the same time, and the result depends on their order. For example both add one to a counter and one addition gets lost. A lock or an atomic operation prevents it.
What does the kernel do? | It is the central part of the operating system. It manages processes, memory, devices and files, and programs ask it for help with system calls.
What is the difference between a program and a process? | A program is a file with instructions on the disk. A process is a program that is running, with its own memory, registers and state. One program can have many processes.""",
"networks": """
What does DNS do? | It translates a name such as example.com into an IP address. The computer asks a resolver, which asks the root, the top level and the responsible server, and saves the answer in a cache.
What is the difference between HTTP and HTTPS? | HTTPS is HTTP inside an encrypted TLS connection. Nobody on the way can read or change the data, and a certificate shows that the server is the right one. It uses port 443 instead of 80.
What are the layers of the OSI model? | Physical, data link, network, transport, session, presentation and application. Each layer uses the one below. For example IP works in the network layer and TCP in the transport layer.
How does the TCP handshake work? | The client sends SYN, the server answers with SYN ACK, and the client sends ACK. After these three steps both sides know the sequence numbers and the connection is open.
What is the difference between a switch and a router? | A switch connects devices inside one network and uses MAC addresses. A router connects different networks and finds the way for packets with IP addresses.
What is a subnet mask? | It shows which part of an IP address is the network and which part is the host. For example 255.255.255.0 leaves 8 bits for hosts, so 254 devices can be used.
What is the difference between a public and a private IP address? | A public address is unique on the internet. A private address is used only inside a home or company network, for example 192.168. NAT in the router translates between them.
What does a firewall do? | It checks the traffic that comes in and goes out and allows or blocks it with rules, for example by address, port or program. It protects a network from unwanted access.""",
"oop": """
What is the difference between a class and an object? | A class is the plan with data and methods. An object is one real thing made from this plan with its own values. For example Car is a class, and my red car is an object.
What is the difference between an abstract class and an interface? | An abstract class can have finished methods and data, and a class extends only one of it in Java. An interface describes what a class must be able to do, and a class can implement many.
What is encapsulation? Give an example. | Data and the methods that change it are kept together, and the data is hidden. For example a bank account has a private balance, and only deposit and withdraw can change it after a check.
What is polymorphism in real code? | The same call behaves differently for different objects. For example a list of shapes calls area on each one, and a circle and a square calculate it in their own way.
What is a constructor? | A special method that runs when an object is created and sets its first values. It has the name of the class and no return type. It can be overloaded with different parameters.
Why do many people prefer composition over inheritance? | With composition a class has another object and uses it, so parts can be exchanged and stay independent. Deep inheritance connects classes tightly, and a change in the parent can break the children.
What is the diamond problem? | A class inherits from two classes that have the same parent, so it is not clear which version of a method is used. C++ solves it with virtual inheritance. Java does not allow two parent classes.
What is a static method? | It belongs to the class and not to an object, so it is called without creating one. It cannot use the data of an object directly. It fits small helper functions.""",
"python": """
What is the difference between a list and a tuple in Python? | A list can be changed and uses square brackets. A tuple cannot be changed, uses round brackets, is a little faster and can be a key of a dictionary if its items are hashable.
What is a dictionary in Python, and how fast is it? | It stores pairs of a key and a value in a hash table. Finding, adding and deleting take constant time on average. The keys must be hashable, so a list cannot be a key.
What is a decorator? | A function that takes another function and gives back a new one with extra behaviour, written with the at sign. For example it measures the time or checks the login before a function runs.
What is the difference between a shallow copy and a deep copy? | A shallow copy makes a new outer object, but the inner objects are shared. A deep copy also copies all inner objects. With a nested list, a change inside shows in the shallow copy.
What does a generator do? | It gives values one at a time with yield and remembers its place. So it needs little memory, for example when a very large file is read line by line.
What is the global interpreter lock? | A lock in the normal Python that lets only one thread run Python code at a time. Threads still help while waiting for files or the network. For heavy calculation use several processes.
How do you handle errors in Python? | Put the risky code in try, and catch a specific exception with except. Else runs without an error, and finally runs always, for example to close a file. Do not catch everything silently.
What is a list comprehension? | A short way to make a list from another sequence in one line, with an optional condition. For example the squares of all even numbers. It is readable for simple cases only.
What is the difference between is and == in Python? | The double equals compares the values. The word is checks if both names refer to the same object in memory. Use is for None.
Why is a list a dangerous default value of a parameter? | The default is created only once, when the function is defined, so all calls share the same list. Use None as default and create a new list inside the function.""",
"java": """
What is the difference between JDK, JRE and JVM? | The JVM runs the bytecode. The JRE contains the JVM and the libraries for running programs. The JDK contains all this and the tools for developers, such as the compiler.
Why are strings immutable in Java? | A string cannot be changed after it was created. So it can be shared in the string pool, is safe for threads, and is safe as a key of a hash map. Use StringBuilder for many changes.
What is the difference between == and equals in Java? | The double equals compares references, so whether it is the same object. The equals method compares the content if the class defines it, for example for strings.
What is the difference between ArrayList and LinkedList? | ArrayList uses an array, so reading by index is fast, but inserting in the middle moves elements. LinkedList connects nodes, so it changes quickly at the ends, but reading by index is slow.
How does garbage collection work in Java? | The JVM finds objects that can no longer be reached from the running program and frees their memory. New objects are checked more often than old ones. You cannot force it, only suggest it.
What is the difference between checked and unchecked exceptions? | Checked exceptions such as IOException must be caught or declared, and the compiler checks this. Unchecked exceptions such as NullPointerException come from mistakes in the program and appear at run time.
What do final, finally and finalize mean? | Final makes a variable constant, or stops overriding and inheritance. Finally is a block that runs after try and catch. Finalize was called before garbage collection and is outdated.
How does a HashMap work in Java? | The hash code of the key chooses a bucket. Keys in the same bucket are compared with equals, and long chains become trees. So equal objects must have the same hash code.
How do you create a thread in Java? | Implement Runnable or Callable and give it to a thread or, better, to an executor service. You can also extend Thread. Call start and not run, and protect shared data.
What does the keyword static mean in Java? | The member belongs to the class and is shared by all objects. It is used without an object, for example the main method. A static method cannot use the data of an object directly.""",
"c": """
What is a pointer? | A variable that stores the address of another variable. The star reads or changes the value at this address, and the ampersand gives an address. It is used for arrays, dynamic memory and to change values in functions.
What is the difference between malloc and calloc? | Both reserve memory on the heap. Malloc takes the size and leaves the content unset. Calloc takes the number and the size and sets everything to zero. Check for NULL and call free later.
What is a memory leak? | Memory on the heap was reserved but never freed, and its address is lost. The program uses more and more memory. Free everything that you reserve, and in C++ use smart pointers.
What is the difference between call by value and call by reference? | By value the function gets a copy, so the original does not change. By reference or with a pointer it works with the original and can change it, and a big object is not copied.
What is the difference between a structure and a union in C? | In a structure each member has its own memory. In a union all members share the same memory, so only one is valid at a time and the size is that of the biggest member.
What does the keyword static do in C? | A static local variable keeps its value between the calls of a function. A static global variable or function can be used only inside its own file.
What is a dangling pointer? | A pointer to memory that was already freed or to a local variable that no longer exists. Using it is undefined behaviour. Set the pointer to NULL after free.
What is a virtual function in C++? | A function of the base class that is chosen at run time by the real type of the object, when it is called through a base pointer. This makes polymorphism possible. The destructor should also be virtual.
What is the difference between new and malloc in C++? | New is an operator that reserves memory and calls the constructor, and it gives the right type. Malloc is a function that only reserves bytes. New belongs to delete, and malloc belongs to free.
What happens from the source code of a C program to the running program? | The preprocessor handles include and define, the compiler makes assembly, the assembler makes object code, and the linker connects it with libraries to one executable file.""",
"web": """
What is a REST API? | A way to offer data with web addresses and the methods GET, POST, PUT and DELETE. Each request has everything that the server needs, so it is stateless. The answer is mostly JSON with a status code.
What is the difference between GET and POST? | GET reads data, has its parameters in the address and can be cached or saved as a bookmark. POST sends data in the body to create or change something, and is not repeated automatically.
What is the difference between a cookie and local storage? | Both save data in the browser. A cookie is small and is sent to the server with each request. Local storage is bigger and stays in the browser. A login cookie should be HttpOnly.
What is SQL injection, and how do you prevent it? | An attacker types SQL into a field and changes the query. Use prepared statements with parameters, never join text into the query, and check the input on the server.
What does a promise do in JavaScript? | It stands for a result that comes later. It is pending, then fulfilled or rejected. You use then and catch, or async and await, for example for a request with fetch.
What is the difference between let, const and var? | Let and const are valid only in their block, var in the whole function. Const cannot be assigned again, but an object inside can change. Var is lifted to the top and leads to mistakes.
How do you make a website work on a phone? | Use a flexible layout with flexbox or grid, relative units, the viewport tag and media queries. Start with the small screen, make buttons big enough and test on a real phone.
What does the status code 404 mean, and what does 500 mean? | 404 means that the page was not found, so the problem is the request. 500 means an error inside the server. Codes with 200 are successful, and with 300 they redirect.
What is Git, and why do teams use it? | Git saves versions of the code. Each person works on a branch, and changes are reviewed and merged. You can see who changed what and go back to an older version.
What is cross site scripting? | An attacker puts a script into a page, for example in a comment, and it runs in the browser of other people. Escape the output, check input, and use a content security policy.""",
"electronics": """
What is the difference between a microcontroller and a microprocessor? | A microcontroller has processor, memory and inputs and outputs on one chip and controls one task with little power. A microprocessor needs external memory and is made for general computing.
What is an interrupt? | A signal that stops the running program for a moment. The processor saves its state, runs a short interrupt routine and continues. It reacts faster than asking the device again and again.
Compare UART, SPI and I2C. | UART uses two wires without a clock between two devices. SPI is fast and uses four wires with one select line for each device. I2C uses two wires for many devices with addresses, but is slower.
What does a pull up resistor do? | It connects an input to the supply, so the input is clearly high when a switch is open. Without it the input floats and gives random values. Pressing the switch pulls it to ground.
What is pulse width modulation? | A digital output switches on and off quickly, and the duty cycle sets the average power. It is used to control the speed of a motor or the brightness of an LED.
What is the difference between a latch and a flip flop? | A latch reacts to the level of its enable signal, so it is open the whole time. A flip flop reacts only to the edge of the clock, which makes the timing easier to control.
What does an analog to digital converter do? | It measures an analog voltage at fixed times and changes it to a number. The bits set the resolution, for example 10 bits give 1024 steps. The sampling rate must be more than twice the highest frequency.
What is the job of a watchdog timer? | It restarts the system if the program hangs. The program must reset the timer regularly. If it does not, because of an error, the timer runs out and resets the controller.
How does a transistor work as a switch? | A small current at the base, or a voltage at the gate of a MOSFET, controls a bigger current. In cut off it is open, in saturation it is closed. An inductive load needs a diode.
What is a real time operating system? | It finishes tasks within a guaranteed time. A scheduler starts tasks by priority, and queues or semaphores connect them. It is used when a late reaction would be an error, for example in a brake.""",
}
SUBJECTS = {key: [tuple(part.strip() for part in line.split("|")) for line in lines.strip().splitlines()] for key, lines in _LINES.items()}

MORE_HR = [
    ("Walk me through a normal day in your last project.", "What you did yourself, with whom you talked, the tools, and one decision that you made.", "project built team tested used decided"),
    ("What did your teachers or friends ask you to change about yourself?", "One honest point, what you did about it, and what is better now.", "feedback changed improved now better"),
    ("Tell me about a time when you led other people.", "The situation, how you shared the work, one difficulty and the result.", "team led task result helped"),
    ("Tell me about a time when you had very little time.", "What was due, what you did first, what you left out, and how it ended.", "deadline first plan finished time"),
    ("How do you react when somebody criticises your work?", "You listen, ask for an example, change what is right and stay polite. Give one real example.", "listen example changed learned feedback"),
    ("What motivates you?", "Something real, such as solving a problem or seeing people use your work, with an example that proves it.", "example project solve learn use"),
    ("What do you do when you do not know the answer to something at work?", "You try it yourself for a fixed time, read, then ask a clear question, and write the answer down.", "try read ask learn team"),
    ("Tell me about a time when you helped somebody.", "Who had which problem, what you did, and what was better afterwards.", "helped explained problem result friend"),
    ("How do you keep up with new technology?", "Name one or two real sources and one thing that you tried because of them.", "read course tried built learn"),
    ("What is the most difficult decision that you have made so far?", "The choice, your reasons for and against, the decision and what came out of it.", "decided reason chose result learned"),
    ("How would your best friend describe you?", "Two qualities that fit the work, each with a short proof.", "friend helped example always team"),
    ("What do you know about the work in this job?", "The daily tasks in your own words, one skill that you already have for it and one that you want to learn.", "work skill learn code test team"),
]
CLOSING = ("Do you have any questions for me?", "One or two real questions about the work, the training, the team or the first months. Not only salary or holidays, and never “no, nothing”.", "team training work project learn first")
