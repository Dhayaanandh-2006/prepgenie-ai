// The topic browser on the home page.
const SUBJECTS = {
  "Aptitude": {
    "Quantitative Aptitude": "Percentage, Profit and Loss, Simple Interest, Compound Interest, Ratio and Proportion, Mixture and Alligation, Partnership, Averages, Problems on Ages, Time and Work, Pipes and Cisterns, Time Speed and Distance, Problems on Trains, Boats and Streams, Number System, HCF and LCM, Logarithm, Mensuration, Height and Distance, Coordinate Geometry, Arithmetic Progression, Geometric Progression, Permutations and Combinations, Probability",
    "Data Interpretation": "Bar Charts, Pie Charts, Line Graphs, Data Tables, Data Sufficiency",
    "Logical Reasoning": "Number Series, Coding and Decoding, Blood Relations, Seating Arrangement, Direction Sense, Syllogism, Clocks, Calendars, Logical Puzzles",
    "Verbal Reasoning": "Analogy, Classification Reasoning, Statement and Assumption, Statement and Conclusion, Cause and Effect, Critical Reasoning",
    "Non Verbal Reasoning": "Mirror Images, Paper Folding, Pattern Completion, Cubes and Dice",
    "Verbal Ability": "Synonyms, Antonyms, English Tenses, Subject Verb Agreement, English Prepositions, Active and Passive Voice, Direct and Indirect Speech, Reading Comprehension",
  },
  "Programming": {
    "Data Structures": "Arrays, Linked List, Stack Data Structure, Queue Data Structure, Hash Table, Binary Search Tree, Heap Data Structure, Graph Data Structure, Trie",
    "Algorithms": "Binary Search, Sorting Algorithms, Recursion, Dynamic Programming, Greedy Algorithm, Backtracking, Breadth First Search, Depth First Search, Time Complexity",
    "Python": "Python Lists, Python Dictionaries, Python Functions, Python Decorators, Python Generators, Python Exceptions",
    "Java": "Java Collections, Java Inheritance, Java Interfaces, Java Exception Handling, Java Multithreading, Java Strings",
    "C and C++": "Pointers in C, C Structures, Dynamic Memory Allocation in C, C++ Virtual Functions, C++ Templates, C++ Standard Template Library",
  },
  "Core subjects": {
    "Databases": "SQL Joins, Database Normalization, ACID Transactions, Database Index, Relational Keys, SQL Group By",
    "Operating Systems": "Process Scheduling, Deadlock, Virtual Memory, Paging, Semaphores, Threads and Processes",
    "Computer Networks": "OSI Model, TCP and UDP, IP Addressing, Subnetting, DNS, HTTP and HTTPS",
    "OOP": "Encapsulation, Inheritance, Polymorphism, Abstraction, SOLID Principles",
    "Electrical": "Ohm's Law, Kirchhoff's Laws, Transformers, Semiconductor Diode, Operational Amplifier, Logic Gates",
  },
};

const tabBar = document.getElementById("browse-tabs");
const groupBar = document.getElementById("browse-groups");
const chipBox = document.getElementById("browse-topics");
chipBox.setAttribute("role", "tabpanel");

function pickSubject(subject) {
  for (const tab of tabBar.children) {
    const on = tab.textContent === subject;
    tab.setAttribute("aria-selected", on);
    tab.tabIndex = on ? 0 : -1;
    if (on) { tabBar.style.setProperty("--x", tab.offsetLeft + "px"); tabBar.style.setProperty("--w", tab.offsetWidth + "px"); }
  }
  const groups = Object.keys(SUBJECTS[subject]);
  groupBar.replaceChildren(...groups.map((g) => el("button", { type: "button", onclick: () => pickGroup(subject, g) }, g)));
  pickGroup(subject, groups[0]);
}

function pickGroup(subject, group) {
  for (const button of groupBar.children) button.setAttribute("aria-pressed", button.textContent === group);
  chipBox.replaceChildren(...SUBJECTS[subject][group].split(", ").map((name, i) => {
    const chip = el("button", { type: "button", onclick: () => selectTopic(name) }, name);
    chip.style.setProperty("--i", i);                    // each chip appears a little later
    return chip;
  }));
  showSelected();
}

tabBar.append(...Object.keys(SUBJECTS).map((s) => el("button", { type: "button", role: "tab", "aria-controls": "browse-topics", onclick: () => pickSubject(s) }, s)));
tabBar.onkeydown = (event) => {
  const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
  if (!move) return;
  const all = [...tabBar.children], next = all[(all.indexOf(document.activeElement) + move + all.length) % all.length];
  pickSubject(next.textContent);
  next.focus();
};
pickSubject("Aptitude");

function placeLine() {                                     // fonts and window size change the tab widths
  const tab = tabBar.querySelector("[aria-selected=true]");
  tabBar.style.setProperty("--x", tab.offsetLeft + "px");
  tabBar.style.setProperty("--w", tab.offsetWidth + "px");
}
document.fonts.ready.then(placeLine);
addEventListener("resize", placeLine);
