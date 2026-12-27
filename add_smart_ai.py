"""Connects the chat to Gemini. Get a free key at https://aistudio.google.com/apikey, then run:  python add_smart_ai.py"""
import sys

import requests
from dotenv import set_key

import config

# The chat asks the first one. If it is busy, the chat asks the next one.
WANTED = ("gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-flash-lite-latest")
URL = "https://generativelanguage.googleapis.com/v1beta/openai"


def models_of(key):
    """The wanted models that this key can use. This also works while the models are busy."""
    try:
        reply = requests.get(f"{URL}/models", headers={"Authorization": f"Bearer {key}"}, timeout=30)
    except requests.RequestException:
        sys.exit("There is no internet connection, or Google does not answer. Nothing was saved.")
    if reply.status_code in (400, 401, 403):
        sys.exit("Google says the key is wrong. Copy it again. Nothing was saved.")
    if not reply.ok:
        sys.exit(f"Google answered with error {reply.status_code}. Try again in a few minutes. Nothing was saved.")
    names = {model["id"].removeprefix("models/") for model in reply.json()["data"]}
    return [name for name in WANTED if name in names] or sys.exit("This key has none of the wanted models. Nothing was saved.")


if __name__ == "__main__":
    print("Copy your key from https://aistudio.google.com/apikey. Then click here with the RIGHT mouse button to paste it.")
    key = "".join(c for c in input("Key: ") if c.isprintable()).strip()
    if not key:
        sys.exit("No key was pasted.")
    models = models_of(key)
    env = config.BASE_DIR / ".env"
    for name, value in (("SMART_AI_URL", URL), ("SMART_AI_MODEL", ",".join(models)), ("SMART_AI_KEY", key)):
        set_key(env, name, value)
    print("The key works. Saved in .env. Restart the website: python app.py")
