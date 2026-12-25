"""The study chat. A small AI from Ollama on this computer answers. Without it, saved solutions and a line reader help."""
import json
import threading

import requests

import config
from ai.explain_code import explain_code

RULES = """You are a friendly tutor for students who prepare for placement tests in India.
Use short, simple English. Explain step by step with numbered steps. Use a small example with real numbers.
When you explain code, go through it line by line in the order in which it runs.
If a checked answer is given below, it is correct. Never say something that contradicts it.
If the student asks for a hint, give only a hint and not the answer.
If you are not sure, say so. Write plain text. Put code between ``` lines."""
MOST_CONTEXT = 9000
KEEP = "30m"                            # the model stays in memory for this time after the last question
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


def answer(messages, about, code, language, problem, kind):
    """Yields pieces of text. about: {"text", "hints", "steps", "solution"} of the open question, or None."""
    if (kind == "hint" and about and about["hints"]) or not ollama_ready():      # saved hints do not give the answer away
        yield built_in(messages[-1]["content"], about, code, language, problem, kind)
        return
    if not ollama_loaded():
        yield "The AI is starting. This can take some minutes the first time. Until then, here is the saved help.\n\n"
        yield built_in(messages[-1]["content"], about, code, language, problem, kind)
        return
    context = RULES
    if about:
        context += f"\n\nTHE QUESTION\n{about['text']}\n\nCHECKED ANSWER\n{about['solution']}"
    if code:
        context += f"\n\nTHE STUDENT'S CODE ({language})\n{code}"
    if problem:
        context += f"\n\nWHAT HAPPENED WHEN IT RAN\n{problem}"
    body = {"model": config.CHAT_MODEL, "stream": True, "keep_alive": KEEP, "options": {"temperature": 0.2, "num_ctx": 6144, "num_predict": 900},
            "messages": [{"role": "system", "content": context[:MOST_CONTEXT]}, *messages[-8:]]}
    try:
        with requests.post(f"{config.OLLAMA_URL}/api/chat", json=body, stream=True, timeout=(5, 180)) as reply:
            reply.raise_for_status()
            for line in reply.iter_lines():
                if line:
                    yield json.loads(line).get("message", {}).get("content", "")
    except (requests.RequestException, ValueError):
        yield "\n\nThe AI stopped answering. Please try again."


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
    return ("Right now I can only help with an open question or with code, because the free AI is not running. "
            "Open a question and press “Explain”, or type code on the Compiler page.")
