"""The words behind the Tools pages. All of it is written for this website."""

# (address, title, text, group)
TOOLS = [
    ("/mock", "Mock tests", "Tests with parts and a clock, and a report at the end.", "Practice"),
    ("/daily", "Daily questions", "10 questions a day and a streak.", "Practice"),
    ("/ai-interview", "AI interview", "Speak with AI Genie HR, or train with AI Genie Coach.", "Practice"),
    ("/interview", "Typed interview", "Five questions with points and tips.", "Practice"),
    ("/tools/speed", "Speed maths", "Solve as many sums as you can in 60 seconds.", "Practice"),
    ("/tools/english", "English practice", "Spot the error, sentence order and reading.", "Practice"),
    ("/tools/writing", "Email and essay writing", "Write against the clock and get corrections.", "Practice"),
    ("/tools/speaking", "Speaking test", "Read aloud, repeat sentences and talk about a topic.", "Practice"),
    ("/code", "Compiler", "Coding problems in C, C++, Java and Python.", "Practice"),
    ("/tools/dsa", "Coding tracker", "Well-known problems by topic. Tick what you solved.", "Practice"),
    ("/tools/gd", "Group discussion", "Topics, points for both sides and a speaking clock.", "Practice"),
    ("/tools/intro", "Self-introduction", "Fill in five lines and get your one-minute introduction.", "Interview"),
    ("/tools/star", "STAR answers", "Turn a real story into a clear answer.", "Interview"),
    ("/experiences", "Interview experiences", "Read what other students were asked, and share yours.", "Interview"),
    ("/tools/words", "Job words", "Paste a job description and see what its words mean.", "Interview"),
    ("/resume", "Resume check", "Points and exact tips for your resume.", "Applying"),
    ("/tools/emails", "Email templates", "Mails to recruiters, ready to copy.", "Applying"),
    ("/tools/jobs", "Jobs and contests", "The official pages for jobs, internships and contests.", "Applying"),
    ("/eligibility", "Eligibility", "Compare your marks with the cutoffs.", "Planning"),
    ("/tools/cgpa", "CGPA calculator", "Your CGPA now, and the marks that you still need.", "Planning"),
    ("/plan", "Study plan", "Small tasks for each day until your drive.", "Planning"),
    ("/sheets", "Formula sheets", "Formulas and words to read again before the test.", "Planning"),
]

# topic | points for | points against
DISCUSSIONS = """
Should companies let people work from home? | No travel, so more time and less traffic; Companies can hire from every town; Quiet work is easier at home | New people learn slowly alone; Work and private life mix; Not every home has a room and good internet
Will AI take more jobs than it makes? | Routine work such as data entry is done faster by programs; Small teams can now do the work of large ones; Some people cannot retrain quickly | Earlier machines also created new kinds of work; People must still check, decide and take responsibility; AI makes products cheaper, and that can raise demand
Is a college degree still needed for a software job? | It gives basics such as algorithms and networks; Many companies still filter by degree; It gives friends, projects and time to learn | Skills can be shown with projects; Good courses are free online; Some companies hire by tests only
Should social media have a minimum age of 16? | Young people sleep and concentrate better without it; Bullying often happens there; Age rules exist for driving too | Age is hard to check without collecting private data; It also helps learning and contact; Parents can decide for each child
Electric cars: is India ready? | Lower cost for each kilometre; Cleaner air in cities; Two-wheelers are already changing | Few charging points outside cities; Batteries are expensive and need recycling; Much electricity still comes from coal
Should attendance be compulsory in college? | It builds a regular habit; Labs and discussions need people; Weak students are noticed early | Adults should decide themselves; Being there is not learning; Time could go into projects or internships
Start-up or large company for the first job? | In a start-up you see the whole product; You get responsibility early; Decisions are quick | A large company has training; Pay and job are more secure; You learn how big systems are run
Is online learning as good as a classroom? | You learn at your own speed; The best teachers reach every village; Lessons can be repeated | Many people do not finish; Questions are answered slowly; Labs and team work are missing
Should India have a four-day work week? | Rested people make fewer mistakes; Tests in some companies kept the output the same; Less traffic and energy use | Hospitals and shops need people every day; Longer days can be tiring; Small firms may need more staff
Cash or digital payments? | Fast, and there is always a record; No problem with change; Small shops can take part with a printed code | It fails without network or power; Fraud by phone is growing; Older people may be left out
Is failure a good teacher? | It shows exactly what is missing; It makes people careful and strong; Many products came after failed tries | Only if you look at the reasons; Too many failures take away courage; Learning from others is cheaper
Should coding be taught to every child? | It trains clear thinking; Many jobs use it; Making things is fun | Reading, maths and play come first; Not all schools have teachers and computers; Tools change quickly
Does advertising do more harm than good? | It makes people buy what they do not need; Children cannot judge it; It can give wrong ideas about looks | It tells people about new products; It pays for free websites and news; Rules already stop false claims
Should plastic bags be banned completely? | They stay in nature for a very long time; They block drains in the rain; Cloth bags work well | Poor families and small shops need a cheap answer; Paper bags need water and trees; Collecting and recycling could work too
Teamwork or individual talent: what matters more? | Large work needs many skills; A team goes on when one person is ill; Ideas get better when they are questioned | Some breakthroughs start with one person; Teams can hide lazy members; Talent raises the level of the team
"""

WORDS = {
    "agile": "Work in short steps, show the result often and change the plan when needed.", "scrum": "A way to work agile: short sprints, a daily short meeting and fixed roles.", "sprint": "A work period of one to four weeks with a clear goal.",
    "api": "A fixed way in which one program asks another one for data or work.", "rest": "A common style for APIs on the web that uses addresses and the verbs GET, POST, PUT and DELETE.", "microservices": "One big program split into small services that run on their own.",
    "backend": "The part that runs on the server: rules, data and APIs.", "frontend": "The part that the user sees and touches.", "full stack": "Frontend and backend together.", "devops": "Building, testing and running software in one flow, with many automatic steps.",
    "ci/cd": "Every change is tested and brought to the users automatically.", "docker": "A tool that packs a program with everything it needs, so that it runs the same everywhere.", "kubernetes": "A system that starts, watches and scales many containers.",
    "cloud": "Computers and storage that you rent over the internet.", "aws": "The cloud of Amazon.", "azure": "The cloud of Microsoft.", "gcp": "The cloud of Google.", "sdlc": "The steps of software: plan, design, build, test, release and maintain.",
    "unit testing": "Small automatic tests for single functions.", "regression": "Testing again that old features still work after a change.", "debugging": "Finding and removing the cause of a wrong result.", "version control": "Keeping every change of the code, mostly with Git.",
    "stakeholder": "Everybody who has an interest in the project, such as the customer or the manager.", "client-facing": "You talk to customers yourself.", "sla": "A promise about the service, for example an answer within four hours.", "kpi": "A number that shows if the work goes well.",
    "ctc": "Cost to company: everything the company pays for you in a year. The money you get each month is less.", "in-hand": "The money that reaches your bank account each month.", "service agreement": "You promise to stay for some time, or to pay an amount if you leave earlier. Read it before you sign.", "bond": "Another word for a service agreement.",
    "notice period": "The time between saying that you leave and your last day.", "probation": "The first months, in which the company checks if you fit.", "relocation": "You may have to move to another city.", "rotational shifts": "Your working hours change, and nights are possible.", "on-call": "Outside working hours you must react if something breaks.",
    "saas": "Software that is used over the internet and paid by month or year.", "etl": "Taking data out of systems, cleaning it and loading it into one place.", "data pipeline": "The automatic steps that move and change data.", "machine learning": "Programs that learn a rule from examples.", "nlp": "Computers working with human language.",
    "scalability": "It still works well with many more users.", "latency": "The waiting time until an answer comes.", "throughput": "How much work is done in a second.", "orm": "A tool to use database rows as objects in the code.", "nosql": "Databases without fixed tables, for example MongoDB.", "embedded": "Software inside a device, such as a car or a washing machine.",
    "rtos": "A small operating system that reacts within a fixed time.", "vlsi": "Designing chips with very many transistors.", "firmware": "The software stored inside a device.", "legacy": "Old software that is still in use.", "refactoring": "Making code cleaner without changing what it does.", "deployment": "Bringing a new version to the users.",
}

# (title, subject, text). {name} and the others are filled in on the page.
EMAILS = [
    ("Apply for a job", "Application for {role}, {name}", "Dear hiring team,\n\nI would like to apply for the position of {role} at {company}. I study {course} at {college}.\n\nIn my best project I {project}. I would like to use this experience in your team.\n\nMy resume is attached. I would be glad to talk to you.\n\nKind regards\n{name}\n{phone}"),
    ("Ask for an internship", "Internship as {role}, {name}", "Dear hiring team,\n\nI study {course} at {college} and I am looking for an internship as {role}.\n\nI have already built something in this field: I {project}. At {company} I would like to learn how this is done for real customers.\n\nIs there a place in your team? My resume is attached.\n\nKind regards\n{name}\n{phone}"),
    ("Say thank you after an interview", "Thank you for the interview, {role}", "Dear hiring team,\n\nthank you for your time today. I enjoyed the talk about the work as {role} at {company}, and I am still very interested.\n\nPlease tell me if you need anything else from me.\n\nKind regards\n{name}\n{phone}"),
    ("Ask about the result", "Question about my interview for {role}", "Dear hiring team,\n\nI had an interview for the position of {role} at {company} and would like to ask politely if there is a decision yet.\n\nI am still very interested. Thank you for a short answer.\n\nKind regards\n{name}\n{phone}"),
    ("Ask for another interview day", "Request for another date, {role}, {name}", "Dear hiring team,\n\nthank you for the invitation to the interview for {role}. On that day I have an exam at {college}.\n\nIs another day possible? I am free on the two days after it. I am sorry for the extra work.\n\nKind regards\n{name}\n{phone}"),
    ("Accept an offer", "Acceptance of the offer, {role}", "Dear hiring team,\n\nthank you for the offer as {role} at {company}. I am happy to accept it.\n\nPlease send me the next steps, the joining date and the list of papers that you need.\n\nKind regards\n{name}\n{phone}"),
]

# topic | address on leetcode.com, E/M/H = level
_PROBLEMS = """
Arrays|two-sum E, best-time-to-buy-and-sell-stock E, contains-duplicate E, move-zeroes E, maximum-subarray M, product-of-array-except-self M, merge-intervals M, rotate-array M
Strings|valid-anagram E, valid-palindrome E, longest-common-prefix E, longest-substring-without-repeating-characters M, group-anagrams M, longest-palindromic-substring M
Searching and sorting|binary-search E, merge-sorted-array E, search-in-rotated-sorted-array M, find-first-and-last-position-of-element-in-sorted-array M, kth-largest-element-in-an-array M, sort-colors M
Linked list|reverse-linked-list E, merge-two-sorted-lists E, linked-list-cycle E, middle-of-the-linked-list E, intersection-of-two-linked-lists E, remove-nth-node-from-end-of-list M
Stack and queue|valid-parentheses E, implement-queue-using-stacks E, next-greater-element-i E, min-stack M, daily-temperatures M, largest-rectangle-in-histogram H
Trees|maximum-depth-of-binary-tree E, invert-binary-tree E, symmetric-tree E, diameter-of-binary-tree E, binary-tree-level-order-traversal M, validate-binary-search-tree M, lowest-common-ancestor-of-a-binary-search-tree M
Heap and greedy|assign-cookies E, last-stone-weight E, top-k-frequent-elements M, jump-game M, gas-station M
Graphs|flood-fill E, number-of-islands M, rotting-oranges M, course-schedule M, clone-graph M
Backtracking|subsets M, permutations M, combination-sum M, generate-parentheses M, word-search M, n-queens H
Dynamic programming|climbing-stairs E, house-robber M, coin-change M, unique-paths M, longest-increasing-subsequence M, longest-common-subsequence M, partition-equal-subset-sum M
Bits and maths|single-number E, number-of-1-bits E, missing-number E, happy-number E, powx-n M
"""
_SMALL = {"of", "the", "a", "to", "in", "and", "from", "with", "without", "using", "except", "by"}
_NAMES = {"powx-n": "Pow(x, n)", "n-queens": "N-Queens", "next-greater-element-i": "Next Greater Element I", "number-of-1-bits": "Number of 1 Bits"}


def _title(slug):
    return _NAMES.get(slug) or " ".join(w if i and w in _SMALL else w.capitalize() for i, w in enumerate(slug.split("-")))


PROBLEMS = [(topic, [(slug, _title(slug), {"E": "easy", "M": "medium", "H": "hard"}[level]) for slug, level in (p.split() for p in problems.split(", "))])
            for topic, problems in (line.split("|") for line in _PROBLEMS.strip().splitlines())]
SLUGS = {slug for _, problems in PROBLEMS for slug, _, _ in problems}
GD = [(topic, pro.split("; "), con.split("; ")) for topic, pro, con in (line.split(" | ") for line in DISCUSSIONS.strip().splitlines())]

LINKS = [
    ("Jobs at the companies", "The own pages of the companies. Apply only there or through your college.", [
        ("Soliton", "https://solitontech.com/careers/"), ("Zoho", "https://www.zoho.com/careers/"), ("Amazon", "https://www.amazon.jobs/"), ("TCS", "https://www.tcs.com/careers/india"), ("Microsoft", "https://careers.microsoft.com/"),
        ("Infosys", "https://www.infosys.com/careers/"), ("Wipro", "https://careers.wipro.com/"), ("Accenture", "https://www.accenture.com/in-en/careers"), ("Cognizant", "https://careers.cognizant.com/"), ("Capgemini", "https://www.capgemini.com/in-en/careers/")]),
    ("Internships and jobs for freshers", "Government pages and large collections.", [
        ("National Career Service", "https://www.ncs.gov.in/"), ("AICTE internships", "https://internship.aicte-india.org/"), ("Internshala", "https://internshala.com/"), ("Unstop", "https://unstop.com/")]),
    ("Contests and hackathons", "The dates are on these pages.", [
        ("LeetCode contests", "https://leetcode.com/contest/"), ("Codeforces", "https://codeforces.com/contests"), ("CodeChef", "https://www.codechef.com/contests"), ("HackerEarth", "https://www.hackerearth.com/challenges/"), ("Devfolio", "https://devfolio.co/"),
        ("Smart India Hackathon", "https://www.sih.gov.in/"), ("Google Summer of Code", "https://summerofcode.withgoogle.com/")]),
]
