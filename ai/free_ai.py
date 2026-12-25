"""Option B: free. ddgs searches, trafilatura reads pages, Ollama is the local LLM."""
import requests

import config
from ai import web_pages
from ai.errors import AIError, BadOutput
from ai.json_tools import (BOOLEAN, SYSTEM_RULES, TEXT, ask_with_retry, list_of, obj,
                           parse_json, wrap_web_data)
from ai.usage import save_usage

FACTS_SCHEMA = obj(about_topic=BOOLEAN, facts=list_of(TEXT))


class FreeAI:
    def ask_json(self, prompt, schema, purpose):
        body = {
            "model": config.OLLAMA_MODEL,
            "messages": [{"role": "system", "content": SYSTEM_RULES},
                         {"role": "user", "content": prompt}],
            "format": schema,                                  # forces JSON of this shape
            "stream": False,
            "options": {"temperature": 0.3, "num_ctx": 12000},  # num_ctx = memory size in tokens
        }
        try:
            reply = requests.post(f"{config.OLLAMA_URL}/api/chat", json=body, timeout=900)
        except requests.Timeout as error:
            raise AIError("Ollama took too long. Try a smaller model or fewer questions.") from error
        except requests.RequestException as error:
            raise AIError("Ollama is not running. Open the Ollama app and try again.") from error
        if reply.status_code == 404:
            raise AIError(f"Model not found. Run this first: ollama pull {config.OLLAMA_MODEL}")
        if not reply.ok:
            raise AIError(f"Ollama error {reply.status_code}: {reply.text[:200]}")

        data = reply.json()
        save_usage(config.OLLAMA_MODEL, purpose, data.get("prompt_eval_count", 0),
                   data.get("eval_count", 0), free=True)
        return parse_json(data["message"]["content"], schema)

    def research(self, topic):
        try:
            pages = web_pages.search(topic)
        except Exception as error:     # ddgs has many error types; all mean "search failed"
            raise AIError("Web search failed. Check your internet, or wait a few minutes.") from error

        sources = []
        for page in pages[:12]:
            text = web_pages.read_page(page["url"])
            if len(text) < 500:        # too short to be a real article
                continue
            prompt = (
                f"Study topic: {topic!r}. Read this page. Set about_topic to false if it is not "
                "really about the topic. Otherwise list 4 to 8 key facts from it "
                "(definitions, formulas, properties).\n" + wrap_web_data(text[:8000])
            )
            try:
                found = ask_with_retry(self, prompt, FACTS_SCHEMA, "Research")
            except BadOutput:
                continue
            if found["about_topic"] and found["facts"]:
                sources.append({**page, "facts": found["facts"][:8]})
            if len(sources) == 5:
                break
        return sources
