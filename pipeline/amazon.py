"""The Amazon practice set. New questions of the kinds that candidates report on the web. None is copied."""

MCQ = [
 ("medium", "Which pair of data structures makes both requests of an LRU cache O(1)?", "Hash map and doubly linked list", "The map finds the entry. The list moves it to the front and removes the last one.",
  [("Array and stack", "Finding and moving an entry takes O(n)."), ("Binary search tree and queue", "The tree needs O(log n)."), ("Two heaps", "A heap cannot find a key quickly.")]),
 ("medium", "You need the K largest of N numbers, and K is much smaller than N. Which way needs O(N log K) time and O(K) memory?", "A min-heap that keeps K numbers", "Each number is compared with the smallest one in the heap. The heap never grows above K.",
  [("Sort all numbers", "This takes O(N log N)."), ("Search the largest number K times", "This takes O(N × K)."), ("Put all numbers in a hash map", "A hash map has no order.")]),
 ("easy", "Every road has the same length. Which algorithm finds the way with the fewest roads?", "Breadth-first search", "It visits all places with distance 1, then distance 2, and so on.",
  [("Depth-first search", "It can find a longer way first."), ("Inorder walk", "That is for binary trees."), ("Kruskal", "It builds a spanning tree, not a shortest way.")]),
 ("medium", "The longest part of a text without a repeated letter: which technique needs only O(n)?", "Sliding window", "Both ends of the window only move to the right.",
  [("Check every part of the text", "This takes at least O(n²)."), ("Binary search on the text", "The text is not sorted."), ("Sort the letters", "Sorting destroys the order.")]),
 ("medium", "A sorted list was cut once and the parts were swapped: 6 7 9 1 3 4. How fast can you find a number (all are different)?", "O(log n)", "One half is always sorted. Check whether the number lies in it, and drop the other half.",
  [("O(n)", "It works, but is slower than needed."), ("O(1)", "You do not know the position."), ("O(n log n)", "Sorting again is not needed.")]),
 ("easy", "How can you find a circle in a linked list with O(1) memory?", "A slow and a fast pointer", "In a circle the fast pointer meets the slow one again. Without a circle it reaches the end.",
  [("Save all visited nodes in a set", "It works, but needs O(n) memory."), ("Count the nodes", "The count never ends in a circle."), ("Compare the values of the nodes", "Different nodes can have the same value.")]),
 ("medium", "Courses need other courses first. How do you find an order in which all of them can be taken?", "Topological sort", "Take a course without open requirements, remove it, and repeat. If none is left to take, there is a circle.",
  [("Binary search", "There is nothing sorted to search in."), ("Sort by name", "The names say nothing about the requirements."), ("Two pointers", "They work on lists, not on such a graph.")]),
 ("hard", "K sorted lists have N numbers together. How long does it take to merge them with a min-heap?", "O(N log K)", "The heap holds one number of each list. Each of the N numbers goes in and out once.",
  [("O(N × K)", "This is the time when you look at all K heads each time."), ("O(K log N)", "Each of the N numbers must be moved, so N cannot be missing."), ("O(N²)", "The lists are already sorted, so this is far too much.")]),
 ("easy", "Which data structure is used to visit a tree level by level?", "Queue", "The children wait behind all nodes of the current level.",
  [("Stack", "It would go deep first."), ("Set", "It has no order."), ("Heap", "It sorts by value.")]),
 ("easy", "What must be true so that two pointers from both ends find a pair with a given sum?", "The list is sorted", "If the sum is too small, only the left pointer can make it larger. This needs the order.",
  [("All numbers are positive", "Negative numbers are no problem."), ("The length is even", "The length does not matter."), ("All numbers are different", "Equal numbers are allowed.")]),
 ("medium", "What is the worst search time in a binary search tree that is not balanced?", "O(n)", "Sorted input makes a chain, and you visit every node.",
  [("O(log n)", "This is only true for a balanced tree."), ("O(1)", "This would need a hash table."), ("O(n log n)", "Even a full walk takes only O(n).")]),
 ("medium", "Simple recursive Fibonacci takes exponential time. What is the time when each result is saved?", "O(n)", "Each of the n values is calculated only once.",
  [("O(n²)", "Each value needs only one addition."), ("O(2ⁿ)", "This is the time without saving."), ("O(1)", "n values must still be calculated.")]),
 ("medium", "For each day you want the next warmer day in O(n). What helps?", "A stack of days that still wait", "A warmer day removes all colder days from the stack. Each day goes in and out once.",
  [("Two loops", "This takes O(n²)."), ("A sorted copy", "It loses the order of the days."), ("A queue", "You need the last waiting day first, not the oldest one.")]),
 ("easy", "Which structure is best to find all words that begin with some letters?", "Trie", "Words with the same beginning share the same path.",
  [("Hash map", "It finds only complete words."), ("Stack", "It only shows the last word."), ("Linked list", "You must check every word.")]),
 ("hard", "Numbers arrive one by one. How do you know the median at any time, with O(log n) per number?", "A max-heap for the smaller half and a min-heap for the larger half", "The median is always at the top of one or both heaps.",
  [("Sort again after each number", "This takes O(n log n) each time."), ("Save only the average", "The average is not the median."), ("One min-heap", "Its top is the smallest number.")]),
 ("medium", "What is the average time to find a key in a good hash map, and the worst time in a simple one?", "O(1) and O(n)", "In the worst case all keys land in the same place, and you check them one by one.",
  [("O(1) and O(1)", "Keys can collide."), ("O(log n) and O(n)", "The average does not grow with n."), ("O(n) and O(n²)", "Even the worst case checks each key only once.")]),
]

OUTPUT = [
 ("medium", "def add(x, items=[]):\n    items.append(x)\n    return items\n\nadd(1)\nprint(add(2))", "[1, 2]", "The list in the first line is made only once. All calls share it. This is a well-known mistake.", [("add(1)", "[1]", ""), ("add(2)", "[1, 2]", "the same list")], "Python"),
 ("easy", "text = \"aabbbc\"\ncount = {}\nfor ch in text:\n    count[ch] = count.get(ch, 0) + 1\nprint(max(count, key=count.get), count[\"a\"])", "b 2", "get(ch, 0) gives 0 for a new letter. max with key=count.get finds the letter with the highest count.", [("count", "a: 2, b: 3, c: 1", "")], "Python"),
 ("medium", "nums = [2, 1, 5, 1, 3, 2]\nbest = now = sum(nums[:3])\nfor i in range(3, len(nums)):\n    now += nums[i] - nums[i - 3]\n    best = max(best, now)\nprint(best)", "9", "A window with 3 numbers moves to the right: one number comes in, one goes out.", [("2 1 5", "8", ""), ("1 5 1", "7", ""), ("5 1 3", "9", "best"), ("1 3 2", "6", "")], "Python"),
 ("medium", "import heapq\nh = [5, 1, 4]\nheapq.heapify(h)\nheapq.heappush(h, 0)\nprint(heapq.heappop(h), heapq.heappop(h))", "0 1", "heappop always gives the smallest number.", [("first heappop", "0", ""), ("second heappop", "1", "")], "Python"),
 ("hard", "low, high, steps = 0, 15, 0\nwhile low < high:\n    mid = (low + high) // 2\n    steps += 1\n    if mid < 11:\n        low = mid + 1\n    else:\n        high = mid\nprint(low, steps)", "11 4", "This binary search finds the first number that is not below 11. 16 places need 4 steps.", [("mid = 7", "low = 8", ""), ("mid = 11", "high = 11", ""), ("mid = 9", "low = 10", ""), ("mid = 10", "low = 11", "ends")], "Python"),
 ("medium", "def f(n):\n    return \"\" if n == 0 else f(n // 2) + str(n % 2)\n\nprint(f(10))", "1010", "Each call adds the last binary digit. So it writes 10 in binary.", [("f(1)", "1", ""), ("f(2)", "10", ""), ("f(5)", "101", ""), ("f(10)", "1010", "")], "Python"),
]

NUMBERS = [
 ("easy", "How many times can you halve 1024 items until one is left?", "halvings = log₂(n)", {"n": "number of items"}, ["2¹⁰ = 1024", "So 10 times. This is why binary search is so fast"], "log2(1024)", ""),
 ("easy", "A binary tree has 6 full levels. How many nodes does it have?", "nodes = 2ᵏ − 1", {"k": "number of levels"}, ["1 + 2 + 4 + 8 + 16 + 32", "2⁶ − 1 = 63"], "2**6 - 1", ""),
 ("medium", "A robot goes from the top left to the bottom right cell of a 4 × 4 grid. It moves only right or down. How many ways are there?", "ways = C(6, 3)", {"C(6, 3)": "choose which 3 of the 6 moves go down"}, ["It needs 3 moves right and 3 moves down", "6! / (3! × 3!) = 20"], "comb(6, 3)", ""),
 ("medium", "80% of the requests are answered by a cache in 5 ms. The others need 5 ms for the cache and 100 ms more for the database. What is the average time in ms?", "average = 5 + miss rate × 100", {"miss rate": "part of the requests that need the database"}, ["Every request needs 5 ms", "20% need 100 ms more: 0.2 × 100 = 20", "5 + 20 = 25 ms"], "5 + 0.2 * 100", "ms"),
 ("easy", "3 machines pack 180 boxes in 4 hours. How many hours do 5 machines need for 450 boxes?", "time = boxes / (machines × speed)", {"speed": "boxes per machine and hour"}, ["Speed = 180 / (3 × 4) = 15", "5 machines pack 75 boxes per hour", "450 / 75 = 6 hours"], "450 / (5 * 180 / (3 * 4))", "h"),
 ("medium", "A van drives 60 km at 30 km/h and then 60 km at 60 km/h. What is the average speed for the whole way?", "average speed = total distance / total time", {}, ["Time = 2 h + 1 h = 3 h", "120 / 3 = 40 km/h. It is not 45, because the slow part takes longer"], "120 / (60 / 30 + 60 / 60)", "km/h"),
 ("easy", "10 warehouses are all connected directly with each other. How many connections are there?", "connections = n(n − 1) / 2", {"n": "number of warehouses"}, ["Each one has 9 connections: 90", "Each connection was counted twice: 45"], "10 * 9 / 2", ""),
 ("medium", "You climb 6 stairs and take 1 or 2 stairs with each step. How many different ways are there?", "ways(n) = ways(n − 1) + ways(n − 2)", {"n": "number of stairs"}, ["1 stair: 1 way, 2 stairs: 2 ways", "3, 5, 8, 13", "6 stairs: 13 ways"], "5 + 8", ""),
]

STAR = "Use four parts: the situation, your task, what you did, and the result with a number. "
INTERVIEW = [
 ("Tell me about a time when you did more than you had to. (Ownership)", STAR + "Choose a case where you saw a problem that was nobody's task, and you solved it completely.", [("What would have happened without you?", "Describe the damage honestly. Do not make it bigger.")]),
 ("Tell me how you understood what a user really needed. (Customer Obsession)", STAR + "Say how you asked or watched the user, what surprised you, and what you changed because of it.", [("How did you know that it helped?", "Name a number or a sentence that the user said.")]),
 ("Tell me about a decision that you had to make quickly, without all the facts. (Bias for Action)", STAR + "Say which facts were missing, why waiting was worse, and that the decision could be changed later.", [("Would you decide the same way today?", "Say what you learned.")]),
 ("When did you disagree with your team? (Have Backbone; Disagree and Commit)", STAR + "Show that you gave facts and stayed polite, and that you fully supported the decision in the end.", [("Were you right?", "An honest no is fine, if you say what you learned.")]),
 ("Describe a problem whose cause was hard to find. (Dive Deep)", STAR + "Go step by step: what you saw, what you measured, which ideas were wrong, and the real cause.", [("How do you make sure that it does not come back?", "A test, an alarm or a check.")]),
 ("Tell me about a mistake or a failed project. (Earn Trust)", "Choose a real mistake that was yours. Say how you told the others, how you repaired it, and what you do differently now. Do not blame anybody.", [("What did your team say?", "Be honest and short.")]),
 ("What did you learn by yourself in the last months? (Learn and Be Curious)", "Name one topic, why it interested you, and what you built with it.", [("What was difficult?", "Name one point and how you understood it.")]),
 ("A coding question: how do you talk while you solve it?", "Repeat the question with your own words. Ask about limits and special cases. Say the simple way and its time. Improve it. Then write the code, and test it by hand with a small example.", [("What if you are stuck?", "Say what you tried, and go through a small example. Interviewers often help then.")]),
]

ABOUT = {
    "explanation": "Practice for the Amazon online test and interviews: data structures, algorithms, running time and the Leadership Principles. These are new questions of the kinds that candidates report. They are not real test papers.",
    "formulas": [{"formula": f, "meaning": m} for f, m in [
        ("binary search: O(log n)", "Each step drops half of a sorted list."),
        ("sorting: O(n log n)", "The usual time of merge sort and of the ready-made sort functions."),
        ("BFS and DFS: O(V + E)", "V is the number of places and E the number of connections."),
        ("heap: O(log n) to add or remove, O(1) to look at the top", "Good for the K largest numbers."),
    ]],
    "key_points": ["Learn the patterns: hash map, two pointers, sliding window, BFS and DFS, heap, binary search, dynamic programming.", "Always say the time and the memory of your solution.",
                   "Prepare real stories from your projects for the Leadership Principles.", "Test your code with an empty list, one element and equal values."],
}

# The subject of each question, in the same order. The letters are explained in question_sets.py.
AREAS = {"MCQ": "DDDDDDDDDDDDDDDD", "NUMBERS": "DDNNNNNN"}
