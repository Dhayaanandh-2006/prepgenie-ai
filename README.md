# PrepGenie AI

Type any topic. The website researches it on the web, writes placement-style questions with
source links, checks every answer a second time, and keeps answers hidden until you click
**View Answer**.

## Set up on Windows (VS Code)

1. Install Python 3.12 or 3.13 from python.org. Tick **Add Python to PATH**.
2. Open this folder in VS Code, then open **Terminal > New Terminal** and run:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   ```

   If `activate` is blocked, run `Set-ExecutionPolicy -Scope Process Bypass` and try again.

3. Open `.env` and choose one option:

   | Option | What to do |
   |---|---|
   | **claude** (paid, better questions) | Set `AI_PROVIDER=claude` and paste your key after `ANTHROPIC_API_KEY=`. Get a key at https://platform.claude.com |
   | **free** (slower, weaker questions) | Set `AI_PROVIDER=free`. Install Ollama from https://ollama.com and run `ollama pull qwen2.5:7b` |
   | **web** (no AI, no key, simplest questions) | Set `AI_PROVIDER=web`. Uses built-in number, reasoning and Python questions, plus sentences from web pages. Answers from pages are not checked a second time |

4. Start the website and open http://localhost:5000

   ```
   python app.py
   ```

Restart `python app.py` after you change `.env`.

## Run the tests

The tests use a pretend AI, so they are free and need no internet.

```
python -m pytest
```

## Folders

| Path | What it does |
|---|---|
| `app.py` | Starts Flask and adds security headers |
| `config.py` | Reads settings from `.env` |
| `database.py` | SQLite tables and connection |
| `safe_math.py` | Calculator without `eval()` |
| `ai/` | Talks to Claude, or to ddgs + trafilatura + Ollama. `chat.py` is the study helper |
| `pipeline/bank.py`, `bank_numbers.py`, `bank_code.py`, `bank_text.py` | Built-in questions for the web option. To add a kind of number problem, add one line to `bank_numbers.py` |
| `pipeline/` | Research, write, check, remove duplicates, background job |
| `pipeline/bank_concepts.py` | Concept questions for programming and core subjects. Add a line to add a question |
| `pipeline/upload.py` | Reads the questions you upload on the **My questions** page |
| `routes/` | Web addresses (pages and `/api/...`) |
| `ml/` | Weak Topics model |
| `templates/`, `static/` | HTML, CSS, JavaScript |
| `motion/` | Source of the animations (only needed to change them) |
| `tests/` | Automatic tests |

See `EXPLAIN.md` to prepare for interview questions about this project.

## Known limits

- Two agreeing AI answers can still both be wrong. Use **Report wrong answer**.
- AI-written code is never run, so code outputs and solutions are marked "Not verified".
- API costs shown are estimates. `DAILY_COST_LIMIT_USD` is checked before each call, so the last
  call can go slightly over it. Set a spending limit in the Claude Console too.
- The website runs on one computer. Do not put it on the internet as it is: the Compiler runs programs with your own rights. It refuses
  requests from other addresses, and a public version needs a separate, closed place to run code, HTTPS and a real web server.
- `claude-opus-5-6` needs an Anthropic account with normal 30-day data retention.

## Compiler

The **Compiler** page runs C, C++, Python and Java. Python always works. Java needs a JDK (`javac`).
C and C++ need this one-line install (or `gcc` and `g++` on the PATH):

```
pip install --target %USERPROFILE%\prepgenie-tools\compilers ziglang
```

The very first C program and the very first C++ program prepare the compiler. This can take from some minutes
to about an hour, because Windows scans every new file. The page stops after 60 seconds, so do it once in a terminal:

```
set ZIG_GLOBAL_CACHE_DIR=%USERPROFILE%\prepgenie-tools\zig-cache
%USERPROFILE%\prepgenie-tools\compilers\ziglang\zig.exe c++ any.cpp -o any.exe
```

After that a program needs about 1 to 4 seconds. A program is stopped after 8 seconds, or if it prints or uses too much.
It runs with your own rights, like in a terminal, so only run code you understand.

**Coding questions** are in `pipeline/challenges.json`. To add one, copy an entry and change it: `samples` are shown,
`hidden` tests only say passed or failed, `minutes` is the time for the clock, `python` and `c` are solutions.
Best times are saved in the browser.

## Study helper (chat)

**Smart AI (Gemini):** make a free key at https://aistudio.google.com/apikey and run `python add_smart_ai.py`. The chat is then answered by
Gemini on the internet. On the free plan Google may read the chats and use them to improve its products, so do not type private details.
Any other AI with an OpenAI-style address also works: set `SMART_AI_URL`, `SMART_AI_MODEL` and `SMART_AI_KEY` in `.env`.
Without a key, without internet or when the free limit is reached, the laptop AI below answers.

The chat uses a small free AI on this computer. Install Ollama from https://ollama.com and run
`ollama pull qwen2.5-coder:3b`. Another model can be set with `CHAT_MODEL` in `.env`. Without Ollama the helper shows
the saved steps and hints and explains simple code lines. The AI can be wrong. The chat is off during a mock test.

## Accounts

Everyone signs up with a name, an email and a password. **The first account is the admin.** Passwords are saved only as a hash. Emails are not checked by sending a mail.
Progress, mock tests and bookmarks belong to one person. Topics and uploaded questions are shared by everyone. All of it is in `prepgenie.db`,
which is not part of the Git repository. For a forgotten password run `python reset_password.py someone@example.com`.

Everyone uses the same **Log in** page. `python set_admin.py` gives the admin a username, a phone number, an email and a new password,
and the admin can then log in with any of the three names, or with the username `admin`. These details are only in the database, never in the code.

Everybody has a **profile** (`routes/profile.py`). The admin has an own area at `/admin` (`routes/admin.py`): who is online, all students, subscriptions and payments.
For everybody else that address does not exist.

**Codes by email:** run `python add_mail.py` once (Gmail address and an app password). After that, a new account is made only with the 6-digit code from the mail (`mailer.py`, `routes/accounts.py`).
With mails switched on, students can also log in with a code by email. `python add_google.py` switches on **Continue with Google** (`routes/google.py`).
Both work only for accounts with a checked email address. The admin always needs the password.

**Photo:** the browser cuts the photo to 320 x 320 before it sends it. Only the person and the admin can open it.
Without it, new accounts need no code.

## Tools

The **Tools** page (`routes/tools.py`, texts in `pipeline/tools.py`) has the coding tracker, group discussion, self-introduction, STAR answers, CGPA, email templates, job words and links to official job pages.
**Speed maths, English, writing and speaking** (`routes/english.py`, `pipeline/english.py`, `static/js/drill.js`): the AI on the internet corrects the emails and essays; without it, simple rules check the length, the form and common mistakes. The speaking test counts how many words were understood.
Students can share interview experiences. The admin reads them at `/admin/experiences` before they are shown.

## Paid Companies section

The **Companies** page costs ₹99 for 30 days (`COMPANIES_PRICE` and `COMPANIES_DAYS` in `.env`). The admin sees it without paying.
The lock also covers saved topics, mock tests, bookmarks, export and what Genie knows about the company questions. The Compiler page stays free.
Payments use Razorpay: make the two API keys in the Razorpay dashboard and run `python add_razorpay.py`. Keys that start with `rzp_test_` move no real money.
The website never sees card or UPI details, and it always asks Razorpay itself if a payment has arrived.

## Plan, daily questions and interview

- **My plan** (`pipeline/plan.py`): enter the day of the drive, and get tasks for each day.
- **Daily questions** (`routes/plan.py`): 10 questions a day, up to 3 of them repeat something that was wrong. A day is a day in India.
- **Interview questions** (`pipeline/interview_questions.py`): ten subjects, a full interview (you, the subject, you again, your own questions) and "My weak answers again". Questions of the last interviews come back last. After each answer there are four skill points and a better version of the student's own words. `honest()` leaves out a version with an invented story or number.
- **Mock interview** (`pipeline/interview.py`): 3, 5, 8 or 10 questions, easy, medium or strict, also from the student's own resume (only the questions are saved, not the resume). The internet AI (`SMART_AI_KEY`) checks the answers. Without it, simple rules check the length, the important words and the example. They cannot see if a fact is wrong.
  **AI interview** (`/ai-interview`, `static/js/talk.js`): AI Genie HR asks aloud, listens, replies and asks a second question. AI Genie Coach trains one question at a time and lets the student try again. The coach also shows a whole example answer to read aloud, with the facts to change in colour (`example()` in `routes/interview.py`, written once for each question). With Gemini Live it is a real conversation: the microphone stays open, the student's voice goes straight to Google, Genie answers after a short silence, and both can interrupt (`phoneEars()` in `static/js/voice.js`, `youSpeak()`, `converse()` and `accept()` in `static/js/talk.js`). Genie prepares its reply in every pause and throws it away if the student goes on. `static/js/voice.js` takes the best voice that works: **Gemini Live** (`ai/live_voice.py`, with the free key of `add_smart_ai.py`; the browser gets only a pass for one conversation, never the key), the natural voices of Edge, or Genie's own voice and ears on this computer (`ai/voice.py`; install them once with `python add_voice.py`, about 350 MB), or the normal voice of the browser. No recording is ever saved. Without a microphone, the student types.
- **Mock test**: tests in the style of a company, and a free general test (`pipeline/exams.py`).

## Companies

The **Companies** page has ten companies with at least 150 questions each. A company has its own questions (`pipeline/tcs.py` and so on), question types that people
reported from earlier years (`pipeline/past_types.py`, with the sources) and a share of the common questions (`pipeline/pool.py`). Rounds, exam patterns and coding questions are in
`pipeline/companies.py`. These are newly written questions, not a trained AI, and not real test papers.
