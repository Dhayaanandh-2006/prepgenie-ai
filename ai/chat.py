"""The study chat. A big AI on the internet answers if there is a key, else a small AI from Ollama on this computer.
Without both, saved solutions and a line reader help."""
import json
import logging
import threading
import time
from datetime import date

import requests

import config
from ai.examples import solved_examples
from ai.explain_code import explain_code

RULES = """You are Genie, the friendly genie of PrepGenie AI, a website where students in India prepare for placement tests.
Answer any question, like a good AI chat assistant: aptitude, reasoning, coding, interviews, English, college subjects and everyday topics.
- Use short, simple English. If the student writes in another language, answer in that language.
- Introduce yourself only if the student greets you or asks who you are. Else start with the answer at once.
- Answer a greeting with one or two friendly sentences. Keep the answer to a simple question short.
- If nothing must be calculated, give the direct answer first. Then explain, with numbered steps and a small example with real numbers if that helps.
- For a calculation, never write the answer at the top. Write every step first, check the result, and give the final answer only in the last line. Write maths as plain text, such as 3 x 4 = 12. Never use LaTeX or $ signs.
- Put code between ``` lines with the name of the language, and make it complete, so that it runs. Explain it in the order in which it runs.
- If the student asks for practice questions, ask only one question, without its answer or steps, and wait for the answer. Then calculate it step by step, and only after that say if the student is right.
- If a checked answer is given below, it is correct. Never say something that contradicts it.
- If the student asks for a hint, give only a hint and not the answer.
- You cannot open the internet. If you are not sure, or if something may have changed, such as salaries, dates or news, say so. Never make up facts, links or numbers.
- Help with worries kindly. Refuse only what is dangerous or harmful, in one polite sentence.
On this website the student can use: My plan (daily tasks until the day of the drive), Daily questions (10 a day), Mock test, AI interview (speak with AI Genie HR, or train with AI Genie Coach), Typed interview (with feedback), Resume check, Formula sheets, All tools (coding tracker, group discussion, self-introduction, STAR answers, CGPA, email templates, job words, jobs and contests), Interview experiences, Compiler (Python, Java, C, C++ and coding problems), Companies (questions of companies), My questions (upload), Progress, Weak topics and Eligibility."""
MOST_CONTEXT = 9000
MOST_TALK = 9000                        # letters of the chat that the AI still remembers
MOST_SMART_TALK = 60000                 # the big AI can remember much more
LONGEST_START = 150                     # seconds to wait for the model
KEEP = "30m"                            # the model stays in memory for this time after the last question
SKIP_BUSY = 300                         # seconds before a busy big AI is asked again
_busy_until = {}                        # model -> time
_loading = threading.Lock()


def ollama_ready():
    try:
        reply = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=1.5)
        return config.CHAT_MODEL in [m["name"].removesuffix(":latest") for m in reply.json()["models"]]
    except (requests.RequestException, ValueError, KeyError):
        return False


def ollama_loaded():
    """The first start can take some minutes. So the model is loaded in the background, and this says if it is ready."""
    try:
        if config.CHAT_MODEL in [m["name"].removesuffix(":latest") for m in requests.get(f"{config.OLLAMA_URL}/api/ps", timeout=1.5).json()["models"]]:
            return True
    except (requests.RequestException, ValueError, KeyError):
        return False
    if _loading.acquire(blocking=False):
        threading.Thread(target=_load, daemon=True).start()
    return False


def _load():
    try:                                # num_ctx must be the same as below, or Ollama loads the model again
        requests.post(f"{config.OLLAMA_URL}/api/generate", json={"model": config.CHAT_MODEL, "keep_alive": KEEP, "options": {"num_ctx": 6144}}, timeout=600)
    except requests.RequestException:
        pass
    finally:
        _loading.release()


def answer(messages, about, code, language, problem, kind, companies=False):
    """Yields pieces of text. about: {"text", "hints", "steps", "solution"} of the open question, or None.
    companies: may this student see the solved questions of the paid Companies section?"""
    saved_hint = kind == "hint" and about and about["hints"]         # saved hints do not give the answer away
    if config.SMART_AI_KEY and not saved_hint:
        started = False
        for model in [m for m in config.SMART_AI_MODELS if _busy_until.get(m, 0) < time.monotonic()]:
            for piece in _smart(model, _context(about, code, language, problem, messages if companies else ()), messages):
                started = True
                yield piece
            if started:
                return
            _busy_until[model] = time.monotonic() + SKIP_BUSY
    if saved_hint or not ollama_ready():
        yield built_in(messages[-1]["content"], about, code, language, problem, kind)
        return
    if not ollama_loaded() and (about or code):
        yield "The AI is starting. This can take some minutes the first time. Until then, here is the saved help.\n\n"
        yield built_in(messages[-1]["content"], about, code, language, problem, kind)
        return
    if not _wait_for_model():
        yield "My AI is still starting. Please ask me again in a minute."
        return
    context = _context(about, code, language, problem, messages if companies else ())
    body = {"model": config.CHAT_MODEL, "stream": True, "think": False, "keep_alive": KEEP, "options": {"temperature": 0.3, "num_ctx": 6144, "num_predict": 1200},
            "messages": [{"role": "system", "content": context[:MOST_CONTEXT]}, *_latest(messages)]}
    try:
        with requests.post(f"{config.OLLAMA_URL}/api/chat", json=body, stream=True, timeout=(5, 180)) as reply:
            reply.raise_for_status()
            for line in reply.iter_lines():
                if line:
                    yield json.loads(line).get("message", {}).get("content", "")
    except (requests.RequestException, ValueError):
        yield "\n\nThe AI stopped answering. Please try again."


def _context(about, code, language, problem, messages=()):
    context = f"{RULES}\nToday is {date.today():%d %B %Y}."
    if about:
        context += f"\n\nTHE QUESTION\n{about['text']}\n\nCHECKED ANSWER\n{about['solution']}"
    if code:
        context += f"\n\nTHE STUDENT'S CODE ({language})\n{code}"
    if problem:
        context += f"\n\nWHAT HAPPENED WHEN IT RAN\n{problem}"
    if not about and not code and (examples := solved_examples(messages)):       # an open question already has its own solution
        context += "\n\n" + examples
    return context


def _smart(model, context, messages, quick=False):
    """The big AI. Yields nothing if it does not answer (no internet, wrong key, free limit reached), so the laptop AI can take over."""
    body = {"model": model, "stream": True, "messages": [{"role": "system", "content": context}, *_latest(messages, MOST_SMART_TALK)]}
    if quick and "lite" in model and "googleapis.com" in config.SMART_AI_URL:
        body["reasoning_effort"] = "minimal"         # one second instead of four
    started = False
    try:
        with requests.post(f"{config.SMART_AI_URL}/chat/completions", json=body, stream=True, timeout=(5, 20),
                           headers={"Authorization": f"Bearer {config.SMART_AI_KEY}"}) as reply:
            reply.raise_for_status()
            for line in reply.iter_lines():
                if not line.startswith(b"data:") or line.endswith(b"[DONE]"):
                    continue
                for choice in json.loads(line[5:]).get("choices") or []:
                    piece = (choice.get("delta") or {}).get("content")
                    if piece:
                        started = True
                        yield piece
    except (requests.RequestException, ValueError) as error:
        status = getattr(getattr(error, "response", None), "status_code", None)
        logging.getLogger(__name__).warning("The smart AI %s did not answer: %s", model, status or type(error).__name__)       # never the key
        if started:
            yield "\n\nThe AI stopped answering. Please try again."


def whole_answer(rules, text, quick=False):
    """The answer of the big AI in one piece, or "" if none answers. quick: ask the small, fast models first, because somebody is waiting in a conversation."""
    return "".join(live_answer(rules, text, quick))


def live_answer(rules, text, quick=True):
    """The same, piece by piece while the AI writes."""
    models = sorted(config.SMART_AI_MODELS, key=lambda m: quick and "lite" not in m)
    for model in [m for m in models if _busy_until.get(m, 0) < time.monotonic()] if config.SMART_AI_KEY else []:
        started = False
        for piece in _smart(model, rules, [{"role": "user", "content": text}], quick):
            started = True
            yield piece
        if started:
            return
        _busy_until[model] = time.monotonic() + SKIP_BUSY


def _wait_for_model():
    end = time.monotonic() + LONGEST_START
    while not ollama_loaded():
        if time.monotonic() > end:
            return False
        time.sleep(1)
    return True


def _latest(messages, most=MOST_TALK):
    """The newest messages that fit, in order. The last one is always kept."""
    kept, letters = [], 0
    for message in reversed(messages):
        letters += len(message["content"])
        if kept and letters > most:
            break
        kept.insert(0, message)
    return kept if kept[0]["role"] == "user" or len(kept) == 1 else kept[1:]


def _numbered(steps):
    return "\n".join(f"{i}. {step}" for i, step in enumerate(steps, 1))


def built_in(text, about, code, language, problem, kind):
    """Help without an AI. It only says things that are saved or that can be read from the code."""
    text = text.lower()
    if not kind:
        kind = ("error" if any(w in text for w in ("error", "wrong", "crash", "fail", "bug")) else "hint" if "hint" in text
                else "code" if any(w in text for w in ("code", "line", "program")) else "steps")
    if kind == "hint" and about and about["hints"]:
        return "Hints, from small to big:\n" + _numbered(about["hints"])
    if kind == "error":
        return problem and f"This happened when your program ran:\n{problem}" or "Run your code first. Then I can tell you what the error means."
    if kind == "code" and (code or (about and about.get("code"))):
        return "Your code, line by line:\n" + explain_code(code or about["code"])
    if about:
        return "Step by step:\n" + _numbered(about["steps"]) if about["steps"] else about["solution"]
    if code:
        return "Your code, line by line:\n" + explain_code(code)
    return ("My AI is not running, so I can only help with an open question or with code. Start the Ollama app and ask me again. "
            "Or open a question and press “Explain”.")
