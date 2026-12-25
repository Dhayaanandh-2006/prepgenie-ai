"""Picks the AI chosen in .env. Both classes have the same two methods:

    research(topic)                 -> list of {"title", "url", "facts"}
    ask_json(prompt, schema, purpose) -> Python dict that matches the schema

The rest of the project does not need to know which AI is running.
"""
import config
from ai.errors import AIError


def get_ai():
    # Imported here, so you only need the packages for the option you use.
    if config.AI_PROVIDER == "claude":
        from ai.claude_ai import ClaudeAI
        return ClaudeAI()
    if config.AI_PROVIDER == "free":
        from ai.free_ai import FreeAI
        return FreeAI()
    if config.AI_PROVIDER == "web":        # no AI: it writes questions itself, without ask_json()
        from ai.web_only import WebOnly
        return WebOnly()
    raise AIError('AI_PROVIDER in .env must be "claude", "free" or "web".')
