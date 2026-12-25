"""More Python programs and coding problems, so that one topic does not repeat itself.

A topic uses every group whose words match its name. RELATED groups only fill the gaps.
"""
from pipeline.bank_text import _p

MORE_PROGRAMS = [
    (r"binary search(?! tree)", [
        ("medium", "a = [2, 4, 4, 4, 9]\nlow, high = 0, len(a)\nwhile low < high:\n    mid = (low + high) // 2\n    if a[mid] < 4:\n        low = mid + 1\n    else:\n        high = mid\nprint(low)", "This version finds the first place where 4 appears."),
        ("hard", "low, high = 1, 50\nwhile low < high:\n    mid = (low + high + 1) // 2\n    if mid * mid <= 50:\n        low = mid\n    else:\n        high = mid - 1\nprint(low)", "Binary search also works on answers: 7 is the largest number whose square is at most 50."),
        ("easy", "import bisect\na = [10, 20, 30]\nprint(bisect.bisect(a, 25))\nprint(bisect.bisect_left(a, 20))", "bisect gives the place where a value would be put to keep the list sorted.")]),
    (r"binary search tree|binary tree", [
        ("easy", "def depth(t):\n    return 0 if t is None else 1 + max(depth(t[1]), depth(t[2]))\nprint(depth((8, (3, (1, None, None), None), None)))", "The longest path 8, 3, 1 has three nodes."),
        ("medium", "def insert(t, x):\n    if t is None:\n        return (x, None, None)\n    v, l, r = t\n    return (v, insert(l, x), r) if x < v else (v, l, insert(r, x))\nt = None\nfor x in [5, 2, 8]:\n    t = insert(t, x)\nprint(t)", "Smaller values go left and larger values go right."),
        ("medium", "t = (8, (3, None, None), (12, (10, None, None), None))\nwhile t[1]:\n    t = t[1]\nprint(t[0])", "Going left until the end finds the smallest value.")]),
    (r"sorting", [
        ("medium", "a = [3, 1, 2]\nfor i in range(1, 3):\n    x, j = a[i], i\n    while j and a[j - 1] > x:\n        a[j] = a[j - 1]\n        j -= 1\n    a[j] = x\n    print(a)", "Insertion sort puts each new item in its place among the items before it."),
        ("hard", "words = ['bb', 'a', 'cc', 'd']\nprint(sorted(words, key=len))\nprint(sorted(words, key=len, reverse=True))", "Python's sort is stable: items of equal length keep their old order, even with reverse=True.")]),
    (r"recursion|backtracking|depth first", [
        ("medium", "def show(n):\n    if n == 0:\n        return\n    print(n, end=' ')\n    show(n - 1)\n    print(n, end=' ')\nshow(3)", "The second print of each call runs only when the inner call has ended."),
        ("hard", "def perms(s, done=''):\n    if not s:\n        print(done, end=' ')\n    for i, ch in enumerate(s):\n        perms(s[:i] + s[i + 1:], done + ch)\nperms('abc')", "Each call fixes one more letter, so all 6 orders are printed.")]),
    (r"linked list", [
        ("easy", "node = (1, (2, (3, None)))\ncount = 0\nwhile node:\n    count += 1\n    node = node[1]\nprint(count)", "The loop visits each node once."),
        ("medium", "node = (1, (2, (3, (4, (5, None)))))\nslow = fast = node\nwhile fast and fast[1]:\n    slow = slow[1]\n    fast = fast[1][1]\nprint(slow[0])", "fast moves two nodes at a time, so slow stops in the middle."),
        ("medium", "a = {'v': 1, 'next': None}\nb = {'v': 2, 'next': a}\na['next'] = b\nnode = a\nfor _ in range(5):\n    print(node['v'], end=' ')\n    node = node['next']", "The two nodes point to each other, so the list is a cycle.")]),
    (r"stack", [
        ("medium", "stack = []\nfor token in '3 4 + 2 *'.split():\n    if token.isdigit():\n        stack.append(int(token))\n    else:\n        b, a = stack.pop(), stack.pop()\n        stack.append(a + b if token == '+' else a * b)\nprint(stack)", "A postfix expression is solved with a stack: (3 + 4) × 2."),
        ("easy", "stack = list('abc')\nout = ''\nwhile stack:\n    out += stack.pop()\nprint(out)", "The last letter added comes out first, so the word is reversed.")]),
    (r"queue|breadth first|graph data", [
        ("medium", "from collections import deque\nq = deque([1, 2, 3])\nq.rotate(1)\nq.appendleft(0)\nprint(list(q))", "rotate(1) moves the last item to the front."),
        ("medium", "graph = {'A': 'BC', 'B': 'D', 'C': 'D', 'D': ''}\nseen, queue = ['A'], ['A']\nwhile queue:\n    for other in graph[queue.pop(0)]:\n        if other not in seen:\n            seen.append(other)\n            queue.append(other)\nprint(seen)", "Near nodes are visited before far ones.")]),
    (r"graph data|breadth first|depth first", [
        ("medium", "edges = [(1, 2), (2, 3), (2, 4)]\ndegree = {}\nfor a, b in edges:\n    degree[a] = degree.get(a, 0) + 1\n    degree[b] = degree.get(b, 0) + 1\nprint(degree)", "Each edge adds one to the degree of both ends.")]),
    (r"heap", [
        ("easy", "import heapq\nprint(heapq.nlargest(2, [4, 9, 1, 7]))\nprint(heapq.nsmallest(1, [4, 9, 1, 7]))", "nlargest gives the biggest values, largest first."),
        ("medium", "import heapq\nh = []\nfor x in [3, 1, 2]:\n    heapq.heappush(h, -x)\nprint(-heapq.heappop(h))", "Storing negative numbers turns a min heap into a max heap.")]),
    (r"trie", [
        ("easy", "words = ['car', 'cat', 'dog']\nprint([w for w in words if w.startswith('ca')])", "This is what a trie finds quickly: all words with one prefix."),
        ("medium", "def nodes(t):\n    return 1 + sum(nodes(c) for c in t.values())\nprint(nodes({'c': {'a': {'r': {}, 't': {}}}}))", "The root and four letters make five nodes.")]),
    (r"dynamic programming", [
        ("medium", "best = here = 0\nfor x in [2, -5, 4, -1, 3]:\n    here = max(0, here + x)\n    best = max(best, here)\nprint(best)", "The best part of the list is 4, −1, 3."),
        ("hard", "n = [0] * 5\nn[0] = 1\nfor coin in [1, 2]:\n    for i in range(coin, 5):\n        n[i] += n[i - coin]\nprint(n)", "n[i] counts the ways to pay i with coins 1 and 2.")]),
    (r"greedy", [
        ("medium", "meetings = [(1, 4), (3, 5), (5, 7)]\nend, count = 0, 0\nfor a, b in sorted(meetings, key=lambda m: m[1]):\n    if a >= end:\n        count, end = count + 1, b\nprint(count)", "Choosing the meeting that ends first leaves the most free time."),
        ("hard", "amount, used = 6, []\nfor coin in [4, 3, 1]:\n    while amount >= coin:\n        amount -= coin\n        used.append(coin)\nprint(used)", "Greedy uses three coins here, but 3 + 3 needs only two. Greedy is not always best.")]),
    (r"time complexity", [
        ("easy", "count = 0\nfor i in range(4):\n    for j in range(i):\n        count += 1\nprint(count)", "The inner loop runs 0 + 1 + 2 + 3 times."),
        ("medium", "count, i = 0, 1\nwhile i < 100:\n    i *= 3\n    count += 1\nprint(count)", "i becomes 3, 9, 27, 81, 243. A loop that multiplies is O(log n).")]),
    (r"python generator", [
        ("easy", "g = (x * x for x in range(3))\nprint(sum(g))\nprint(sum(g))", "A generator can be used only once. The second time it is empty."),
        ("medium", "def show():\n    print('start')\n    yield 1\n    print('end')\nfor x in show():\n    print(x)", "The function stops at yield and goes on when the loop asks again."),
        ("hard", "def outer():\n    yield 0\n    yield from [1, 2]\nprint(list(outer()))", "yield from gives each item of another list.")]),
    (r"python exception|exception handling in python", [
        ("medium", "def f():\n    try:\n        return 'try'\n    finally:\n        print('finally')\nprint(f())", "finally runs before the function really returns."),
        ("medium", "try:\n    x = [1, 2][1]\nexcept IndexError:\n    print('error')\nelse:\n    print('fine', x)", "else runs only when there was no error.")]),
    (r"python decorator", [
        ("medium", "def log(f):\n    def run(*a):\n        print('call', f.__name__)\n        return f(*a)\n    return run\n@log\ndef add(a, b):\n    return a + b\nprint(add(2, 3))", "The wrapper prints first and then calls the real function."),
        ("hard", "def tag(name):\n    def wrap(f):\n        return lambda: f'<{name}>' + f()\n    return wrap\n@tag('a')\n@tag('b')\ndef hi():\n    return 'hi'\nprint(hi())", "The decorator nearest to the function is used first.")]),
    (r"inheritance|polymorphism|encapsulation|abstraction|\boop\b|solid principle", [
        ("medium", "class A:\n    def __init__(self):\n        self.__x = 5\na = A()\nprint(hasattr(a, '__x'))\nprint(a._A__x)", "Two underscores make Python rename the attribute to _A__x."),
        ("hard", "class A:\n    def hi(self):\n        return 'A'\nclass B(A):\n    def hi(self):\n        return 'B' + super().hi()\nclass C(A):\n    def hi(self):\n        return 'C' + super().hi()\nclass D(B, C):\n    pass\nprint(D().hi())", "The search order is D, B, C, A."),
        ("easy", "class Dog:\n    legs = 4\na, b = Dog(), Dog()\na.legs = 3\nprint(a.legs, b.legs, Dog.legs)", "Writing to a.legs makes a new value for a only.")]),
]

missing = _p("easy", "A list holds the numbers from 0 to n, but one number is missing. Find it.", [("[3, 0, 1]", "2"), ("[0, 1]", "2")], ["What would the sum be if nothing were missing?", "Subtract the real sum from it."],
  "def missing(nums):\n    n = len(nums)\n    return n * (n + 1) // 2 - sum(nums)", "The gap between the two sums is the missing number.", "O(n), because the list is added once.", "O(1)")
max_sum = _p("medium", "Find the largest sum of neighbouring items in a list.", [("[2, -5, 4, -1, 3]", "6"), ("[-3, -1]", "-1")], ["A negative running sum never helps.", "At each item, either go on or start again."],
  "def max_sum(nums):\n    best = here = nums[0]\n    for x in nums[1:]:\n        here = max(x, here + x)\n        best = max(best, here)\n    return best", "This is Kadane's algorithm: keep the best sum that ends at each item.", "O(n), because of one pass.", "O(1)")
zeros = _p("easy", "Move all zeros of a list to the end. Keep the order of the other numbers.", [("[0, 3, 0, 5]", "[3, 5, 0, 0]")], ["Remember the place for the next number that is not zero.", "Swap when you find one."],
  "def move(nums):\n    place = 0\n    for i, x in enumerate(nums):\n        if x != 0:\n            nums[place], nums[i] = nums[i], nums[place]\n            place += 1\n    return nums", "Swapping keeps the numbers in order without a second list.", "O(n), because of one pass.", "O(1)")
products = _p("hard", "For each item, return the product of all the other items. Do not divide.", [("[1, 2, 3, 4]", "[24, 12, 8, 6]")], ["Each answer is a left product times a right product.", "Use one pass from each side."],
  "def products(nums):\n    out, left = [], 1\n    for x in nums:\n        out.append(left)\n        left *= x\n    right = 1\n    for i in range(len(nums) - 1, -1, -1):\n        out[i] *= right\n        right *= nums[i]\n    return out", "The first pass stores left products. The second multiplies by right products.", "O(n), because of two passes.", "O(1) besides the answer")
palindrome = _p("easy", "Check whether a text reads the same both ways. Ignore spaces and capital letters.", [("'Never odd or even'", "True"), ("'hello'", "False")], ["Clean the text first.", "Compare letters from both ends."],
  "def palindrome(text):\n    s = text.replace(' ', '').lower()\n    return all(s[i] == s[-1 - i] for i in range(len(s) // 2))", "Only half of the letters must be compared.", "O(n), because each letter is read a fixed number of times.", "O(n)")
anagrams = _p("medium", "Group the words that use the same letters.", [("['tea', 'eat', 'bat']", "[['tea', 'eat'], ['bat']]")], ["Sorted letters are the same for such words.", "Use them as a dictionary key."],
  "def group(words):\n    groups = {}\n    for w in words:\n        groups.setdefault(''.join(sorted(w)), []).append(w)\n    return list(groups.values())", "Words with the same sorted letters share one key.", "O(n × k log k), because each word of k letters is sorted.", "O(n × k)")
longest = _p("hard", "Find the length of the longest part of a text without a repeated letter.", [("'abcabb'", "3"), ("'aaa'", "1")], ["Keep a window without repeats.", "When a letter repeats, move the start past its last place."],
  "def longest(text):\n    last, start, best = {}, 0, 0\n    for i, ch in enumerate(text):\n        if ch in last:\n            start = max(start, last[ch] + 1)\n        last[ch] = i\n        best = max(best, i - start + 1)\n    return best", "The window always holds different letters.", "O(n), because each letter is read once.", "O(k) for k different letters")
first_last = _p("medium", "A sorted list may repeat values. Return the first and last index of a target, or [-1, -1].", [("[1, 4, 4, 4, 8], 4", "[1, 3]"), ("[1, 2], 5", "[-1, -1]")], ["Find the first place that is not smaller than the target.", "Do the same for target + 1."],
  "def find(nums, target):\n    def first(x):\n        low, high = 0, len(nums)\n        while low < high:\n            mid = (low + high) // 2\n            if nums[mid] < x:\n                low = mid + 1\n            else:\n                high = mid\n        return low\n    a = first(target)\n    return [a, first(target + 1) - 1] if a < len(nums) and nums[a] == target else [-1, -1]", "Two binary searches find both ends.", "O(log n), because of two binary searches.", "O(1)")
root = _p("easy", "Find the whole part of the square root of n without sqrt().", [("50", "7"), ("16", "4")], ["If m × m is too big, so is every larger number.", "Search between 0 and n."],
  "def root(n):\n    low, high = 0, n\n    while low < high:\n        mid = (low + high + 1) // 2\n        if mid * mid <= n:\n            low = mid\n        else:\n            high = mid - 1\n    return low", "Binary search works on any range where the answer changes from yes to no once.", "O(log n), because the range halves.", "O(1)")
rotated = _p("hard", "A sorted list of different numbers was rotated. Find its smallest number in O(log n).", [("[6, 8, 1, 3, 5]", "1"), ("[1, 2, 3]", "1")], ["Compare the middle with the last item.", "If the middle is larger, the smallest is on the right."],
  "def smallest(nums):\n    low, high = 0, len(nums) - 1\n    while low < high:\n        mid = (low + high) // 2\n        if nums[mid] > nums[high]:\n            low = mid + 1\n        else:\n            high = mid\n    return nums[low]", "Half of the range is dropped at each step.", "O(log n), because the range halves.", "O(1)")
colours = _p("medium", "A list holds only 0, 1 and 2. Sort it in one pass without sort().", [("[2, 0, 1, 0]", "[0, 0, 1, 2]")], ["Keep three areas: 0s, 1s and 2s.", "Swap 0s to the front and 2s to the back."],
  "def colours(a):\n    low, i, high = 0, 0, len(a) - 1\n    while i <= high:\n        if a[i] == 0:\n            a[low], a[i] = a[i], a[low]\n            low, i = low + 1, i + 1\n        elif a[i] == 2:\n            a[high], a[i] = a[i], a[high]\n            high -= 1\n        else:\n            i += 1\n    return a", "This is the Dutch national flag method.", "O(n), because each step fixes one item.", "O(1)")
merge = _p("medium", "Join all ranges that touch or overlap.", [("[[1, 3], [2, 6], [8, 9]]", "[[1, 6], [8, 9]]")], ["Sort the ranges by their start.", "Compare each range with the last one you kept."],
  "def merge(ranges):\n    out = []\n    for a, b in sorted(ranges):\n        if out and a <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], b)\n        else:\n            out.append([a, b])\n    return out", "After sorting, only neighbours can overlap.", "O(n log n), because of the sort.", "O(n)")
middle = _p("easy", "A linked list is written as nested pairs. Return its middle value in one pass (the second one if there are two).", [("(1, (2, (3, None)))", "2"), ("(1, (2, None))", "2")], ["Use two pointers.", "One moves twice as fast."],
  "def middle(node):\n    slow = fast = node\n    while fast and fast[1]:\n        slow, fast = slow[1], fast[1][1]\n    return slow[0]", "When the fast pointer ends, the slow one is in the middle.", "O(n), because of one pass.", "O(1)")
join = _p("medium", "Merge two sorted linked lists, written as nested pairs, into one sorted list.", [("(1, (4, None)), (2, (5, None))", "(1, (2, (4, (5, None))))")], ["The smaller first value comes first.", "The rest is the same problem again."],
  "def join(a, b):\n    if not a or not b:\n        return a or b\n    if a[0] <= b[0]:\n        return (a[0], join(a[1], b))\n    return (b[0], join(a, b[1]))", "Each call places one node.", "O(n + m), because each node is placed once.", "O(n + m) for the calls")
warmer = _p("medium", "For each day, return how many days to wait for a warmer one, or 0.", [("[30, 28, 29, 33]", "[3, 1, 1, 0]")], ["Keep the days that still wait on a stack.", "A warmer day answers the days on top."],
  "def wait(temps):\n    out, stack = [0] * len(temps), []\n    for i, t in enumerate(temps):\n        while stack and temps[stack[-1]] < t:\n            j = stack.pop()\n            out[j] = i - j\n        stack.append(i)\n    return out", "Each day is put on the stack once and taken off at most once.", "O(n), because each day moves twice at most.", "O(n)")
postfix = _p("medium", "Work out a postfix expression with +, - and *.", [("'3 4 + 2 *'", "14"), ("'9 5 -'", "4")], ["Put numbers on a stack.", "An operator uses the top two numbers."],
  "def solve(text):\n    stack = []\n    for t in text.split():\n        if t in '+-*':\n            b, a = stack.pop(), stack.pop()\n            stack.append(a + b if t == '+' else a - b if t == '-' else a * b)\n        else:\n            stack.append(int(t))\n    return stack[0]", "The order of the two numbers matters for minus.", "O(n), because each token is read once.", "O(n)")
islands = _p("medium", "A grid has 1 for land and 0 for water. Count the islands (joined up, down, left, right).", [("[[1, 1, 0], [0, 0, 0], [0, 1, 1]]", "2")], ["Start a search at each new piece of land.", "Turn visited land into water."],
  "def islands(grid):\n    def sink(r, c):\n        if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c]:\n            grid[r][c] = 0\n            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n                sink(r + a, c + b)\n    count = 0\n    for r in range(len(grid)):\n        for c in range(len(grid[0])):\n            if grid[r][c]:\n                count += 1\n                sink(r, c)\n    return count", "Each search removes one whole island.", "O(rows × columns), because each cell is visited a few times.", "O(rows × columns) for the calls")
order = _p("hard", "Each pair (a, b) means course a comes before b. Return an order for courses 0 to n − 1, or [] if there is none.", [("3, [(0, 1), (1, 2)]", "[0, 1, 2]"), ("2, [(0, 1), (1, 0)]", "[]")], ["Start with courses that need nothing.", "Taking a course can free others."],
  "def order(n, pairs):\n    need = [0] * n\n    for a, b in pairs:\n        need[b] += 1\n    queue = [i for i in range(n) if need[i] == 0]\n    for x in queue:\n        for a, b in pairs:\n            if a == x:\n                need[b] -= 1\n                if need[b] == 0:\n                    queue.append(b)\n    return queue if len(queue) == n else []", "If some courses are never free, the graph has a cycle.", "O(n × p) for p pairs, because the pairs are read for each course.", "O(n)")
height = _p("easy", "A binary tree is written as (value, left, right). Return its number of levels.", [("(5, (3, (1, None, None), None), (8, None, None))", "3")], ["An empty tree has 0 levels.", "A tree has one level more than its deeper side."],
  "def height(t):\n    return 0 if t is None else 1 + max(height(t[1]), height(t[2]))", "The function asks both sides and adds one.", "O(n), because each node is visited once.", "O(h) for height h")
kth_small = _p("medium", "Return the k-th smallest value of a binary search tree written as (value, left, right).", [("(5, (3, None, None), (8, None, None)), 2", "5")], ["Which walk visits the values in sorted order?", "Stop when you have k values."],
  "def kth(t, k):\n    stack = []\n    while True:\n        while t:\n            stack.append(t)\n            t = t[1]\n        t = stack.pop()\n        k -= 1\n        if k == 0:\n            return t[0]\n        t = t[2]", "The inorder walk of a binary search tree is sorted.", "O(h + k) for height h", "O(h)")
stones = _p("medium", "Smash the two heaviest stones again and again. Their difference goes back. Return the last stone, or 0.", [("[2, 7, 4, 1, 8, 1]", "1"), ("[3, 3]", "0")], ["You always need the two largest values.", "Store negative numbers in a min heap."],
  "def last_stone(stones):\n    import heapq\n    heap = [-s for s in stones]\n    heapq.heapify(heap)\n    while len(heap) > 1:\n        a, b = -heapq.heappop(heap), -heapq.heappop(heap)\n        if a != b:\n            heapq.heappush(heap, b - a)\n    return -heap[0] if heap else 0", "The heap gives the heaviest stone quickly.", "O(n log n), because each step costs log n.", "O(n)")
frequent = _p("medium", "Return the k values that appear most often, most frequent first.", [("[1, 1, 1, 2, 2, 3], 2", "[1, 2]")], ["Count first.", "Then pick the k largest counts."],
  "def top(nums, k):\n    import heapq\n    counts = {}\n    for x in nums:\n        counts[x] = counts.get(x, 0) + 1\n    return heapq.nlargest(k, counts, key=counts.get)", "A dictionary counts, and a heap picks the best k.", "O(n log k), because the heap holds k values.", "O(n)")
prefix = _p("medium", "Store words in a trie and return how many words start with a prefix.", [("['car', 'cat', 'dog'], 'ca'", "2")], ["Each letter is one step down.", "Keep a counter in every node."],
  "def count(words, prefix):\n    root = {}\n    for word in words:\n        node = root\n        for ch in word:\n            node = node.setdefault(ch, {'n': 0})\n            node['n'] += 1\n    node = root\n    for ch in prefix:\n        if ch not in node:\n            return 0\n        node = node[ch]\n    return node['n']", "The counter of the last prefix node is the answer.", "O(total letters), because each letter is stored once.", "O(total letters)")
common_start = _p("easy", "Find the longest start that all words share.", [("['flower', 'flow', 'flight']", "'fl'"), ("['a', 'b']", "''")], ["Compare the words letter by letter.", "Stop at the first difference."],
  "def common(words):\n    out = ''\n    for letters in zip(*words):\n        if len(set(letters)) > 1:\n            break\n        out += letters[0]\n    return out", "zip gives all first letters, then all second letters, and so on.", "O(total letters)", "O(k) for the answer")
robber = _p("medium", "Pick numbers with the largest sum, but never two neighbours.", [("[2, 7, 9, 3, 1]", "12"), ("[2, 1, 1, 2]", "4")], ["For each number: take it or skip it.", "If you take it, use the best sum from two places before."],
  "def best(nums):\n    skip = take = 0\n    for x in nums:\n        skip, take = max(skip, take), skip + x\n    return max(skip, take)", "Only the last two results are needed.", "O(n), because of one pass.", "O(1)")
common_part = _p("hard", "Find the length of the longest common subsequence of two texts.", [("'abcde', 'ace'", "3"), ("'abc', 'xyz'", "0")], ["Compare the last letters.", "Store answers for shorter texts in a table."],
  "def lcs(a, b):\n    row = [0] * (len(b) + 1)\n    for x in a:\n        old = row[:]\n        for j, y in enumerate(b, 1):\n            row[j] = old[j - 1] + 1 if x == y else max(old[j], row[j - 1])\n    return row[-1]", "Each cell uses only answers that are already known.", "O(n × m), because the table has n × m cells.", "O(m)")
change = _p("medium", "Pay an amount with the fewest coins of the given values. Return -1 if it is impossible.", [("[1, 3, 4], 6", "2"), ("[2], 3", "-1")], ["Taking the largest coin first can fail here.", "best(a) = 1 + the smallest best(a − coin)."],
  "def change(coins, amount):\n    best = [0] + [float('inf')] * amount\n    for a in range(1, amount + 1):\n        best[a] = min((best[a - c] + 1 for c in coins if c <= a), default=float('inf'))\n    return best[amount] if best[amount] < float('inf') else -1", "Every smaller amount is solved first.", "O(amount × coins)", "O(amount)")
meetings = _p("medium", "Meetings are given as (start, end). How many can one person attend?", [("[(1, 4), (3, 5), (5, 7)]", "2")], ["Which meeting leaves the most time free?", "Sort by the end time."],
  "def attend(meetings):\n    end, count = float('-inf'), 0\n    for a, b in sorted(meetings, key=lambda m: m[1]):\n        if a >= end:\n            end, count = b, count + 1\n    return count", "The meeting that ends first is always a safe choice.", "O(n log n), because of the sort.", "O(1)")
jump = _p("medium", "Each number is the longest jump from its place. Can you reach the last place?", [("[2, 3, 1, 1, 4]", "True"), ("[3, 2, 1, 0, 4]", "False")], ["Track the farthest place you can reach.", "Stop if you stand beyond it."],
  "def can_reach(nums):\n    far = 0\n    for i, x in enumerate(nums):\n        if i > far:\n            return False\n        far = max(far, i + x)\n    return True", "One number, the farthest place, is enough.", "O(n), because of one pass.", "O(1)")
orders = _p("medium", "Return all orders of a list of different numbers.", [("[1, 2, 3]", "[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]")], ["Fix the first number.", "Then order the rest in the same way."],
  "def orders(nums):\n    if not nums:\n        return [[]]\n    return [[x] + rest for i, x in enumerate(nums) for rest in orders(nums[:i] + nums[i + 1:])]", "Each number gets a turn at the front.", "O(n × n!), because there are n! orders.", "O(n × n!)")
queens = _p("hard", "In how many ways can n queens stand on an n × n board so that none attacks another?", [("4", "2"), ("3", "0")], ["Place one queen in each row.", "Remember used columns and diagonals."],
  "def queens(n, row=0, used=()):\n    if row == n:\n        return 1\n    return sum(queens(n, row + 1, used + (c,)) for c in range(n)\n               if all(c != x and abs(c - x) != row - r for r, x in enumerate(used)))", "A wrong place is dropped at once, so most boards are never built.", "O(n!), because each row has fewer free columns.", "O(n) for the calls")
pairs_sum = _p("medium", "Return all lists from the given numbers that add up to a target. A number may be used again.", [("[2, 3, 5], 8", "[[2, 2, 2, 2], [2, 3, 3], [3, 5]]")], ["Take the same number again or move to the next.", "Stop when the sum is too large."],
  "def combos(nums, target):\n    if target == 0:\n        return [[]]\n    if target < 0 or not nums:\n        return []\n    return [[nums[0]] + rest for rest in combos(nums, target - nums[0])] + combos(nums[1:], target)", "Every call has two choices: use the first number or drop it.", "Exponential, because each step has two choices.", "O(target) for the calls")
hanoi = _p("medium", "Return the number of moves for the Tower of Hanoi with n discs, using recursion.", [("3", "7"), ("1", "1")], ["Move n − 1 discs away first.", "Then move the big disc, and the n − 1 discs again."],
  "def hanoi(n):\n    return 0 if n == 0 else hanoi(n - 1) * 2 + 1", "The answer is 2ⁿ − 1.", "O(n), because there is one call for each disc.", "O(n) for the calls")
flatten = _p("easy", "Turn a list of lists, of any depth, into one flat list.", [("[1, [2, [3, 4]], 5]", "[1, 2, 3, 4, 5]")], ["An item is a number or another list.", "Call the function again for a list."],
  "def flatten(items):\n    out = []\n    for x in items:\n        out += flatten(x) if isinstance(x, list) else [x]\n    return out", "The function handles one level and calls itself for the next.", "O(n × d) for depth d, because items are copied at each level.", "O(n)")

MORE_PROBLEMS = [
    (r"binary search(?! tree)", [first_last, root, rotated]), (r"binary search tree|binary tree", [height, kth_small]),
    (r"sorting", [colours, merge]), (r"heap", [stones, frequent]), (r"linked list", [middle, join]),
    (r"stack", [warmer, postfix]), (r"trie", [prefix, common_start]), (r"hash table|hash map|dictionar", [anagrams, longest, frequent]),
    (r"graph data|breadth first|depth first", [islands, order]), (r"dynamic programming", [robber, common_part, change, max_sum]),
    (r"greedy", [meetings, jump]), (r"backtracking", [orders, queens, pairs_sum]), (r"recursion", [hanoi, flatten, orders]),
    (r"time complexity", [missing, max_sum, products]), (r"^arrays?$|python list", [missing, zeros, max_sum, products]),
    (r"python (?!list)", [palindrome, anagrams, flatten]), (r"queue", [islands]),
]
