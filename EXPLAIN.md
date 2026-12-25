# How to explain PrepGenie AI in an interview

## In 30 seconds

"PrepGenie makes placement questions for any topic. It first collects facts from the web, then an
LLM writes questions using those facts. A second LLM call solves each question without seeing the
first answer. If they disagree, my code deletes the question. Everything is saved in SQLite, and a
logistic regression model finds my weak topics."

## What happens after "Make questions"

1. `static/js/home.js` sends the topic to `POST /api/generate` (`routes/topics.py`).
2. If the questions are saved, the topic opens at once. If not, `pipeline/jobs.py` starts a
   background thread and returns a job id.
3. The browser asks `/api/jobs/<id>` every second. This is called **polling**.
4. `pipeline/research.py` collects facts and writes the summary.
5. For each section: `write.py` makes questions, `duplicates.py` removes repeats, `check.py` solves
   them again.
6. The questions that pass are saved with their source.

## Likely questions

**Why research first?** It is a simple form of RAG (retrieval-augmented generation). Real facts in
the prompt reduce made-up answers, and every question can link to its source.

**How do you check an answer?** The second call gets only the question. For MCQ, numbers, code output
and true/false, Python compares the answers. For written answers a third call judges if they
mean the same. Numerical answers are also recalculated by `safe_math.py`.

**Can wrong answers still get through?** Yes. The same model may make the same mistake twice. That is
why there is a report button and a "Not verified" label on code.

**Why not `eval()`?** It runs any Python code, so bad text could delete files. I parse the text into
a syntax tree with `ast` and allow only numbers and basic maths.

**What is prompt injection?** A web page may contain "ignore your rules". I wrap web text in
`<web_data>` tags, tell the model it is only data, and check the output shape. This lowers the
risk but cannot remove it. The model also has no power to run code or change files here.

**How do you stop XSS?** `el()` in `common.js` adds everything as text, never as HTML. A Content
Security Policy also blocks scripts that are not mine.

**How are duplicates found?** Jaccard similarity: shared words divided by all words. 0.8 or more
counts as a repeat.

**How are answers hidden?** The server does not send them until View Answer is clicked, so they are
not in the page source.

## The ML part (`ml/weak_topics.py`)

- **Predicts:** the chance that the next answer is wrong.
- **Why logistic regression?** It gives a probability, works with little data, and its weights are
  easy to explain.
- **Features:** overall, topic and section wrong rate so far; number of topic attempts; if the last
  topic answer was wrong; days since the topic; difficulty.
- **Data leakage:** features are read *before* the attempt is added to the history.
- **Testing:** train on the oldest 75%, test on the newest 25%. No shuffling, because in real life
  we predict the future.
- **Baseline:** always predict my average wrong rate. If the model's Brier score is not better, the
  page shows plain accuracy.
- **Brier score:** the average of (predicted chance - real result)². Lower is better.
- **Why 60 attempts?** With less data the result is mostly luck. Even 60 is small: only 15 are used
  for testing.

## Honest limits and next steps

- One job at a time, stored in memory. For many users I would use a queue such as Celery.
- Jaccard compares words, not meaning. Sentence embeddings would find more repeats.
- There is a login, but the Compiler has no sandbox. It would need one, and limits per person, before going online.
