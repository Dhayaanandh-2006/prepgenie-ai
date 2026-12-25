"""Option A: Claude API with its built-in web search tool.

Docs: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool
"""
import anthropic

import config
from ai.errors import AIError, BadOutput
from ai.json_tools import SYSTEM_RULES, TEXT, list_of, obj, parse_json
from ai.usage import save_usage, stop_if_over_limit

WEB_SEARCH_TOOL = {
    "type": "web_search_20260318",
    "name": "web_search",
    "max_uses": 4,                    # each search costs money
    "allowed_callers": ["direct"],    # simple mode: search results come straight back to us
}
RESEARCH_SCHEMA = obj(sources=list_of(obj(title=TEXT, url=TEXT, facts=list_of(TEXT))))


class ClaudeAI:
    def __init__(self):
        if not config.ANTHROPIC_API_KEY:
            raise AIError("ANTHROPIC_API_KEY is missing. Add it to the .env file and restart.")
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def ask_json(self, prompt, schema, purpose):
        replies = self._send(prompt, schema, purpose)
        return parse_json(_last_text(replies[-1]), schema)

    def research(self, topic):
        prompt = (
            f"Search the web for the study topic: {topic!r}.\n"
            "Pick 4 to 6 reliable pages: textbooks, universities, official docs, well-known "
            "learning sites. Avoid forums and adverts. For each page give its title, its exact "
            "URL from the search results, and 4 to 8 key facts from it in your own words "
            "(definitions, formulas, properties, common mistakes)."
        )
        replies = self._send(prompt, RESEARCH_SCHEMA, "Research", tools=[WEB_SEARCH_TOOL])
        data = parse_json(_last_text(replies[-1]), RESEARCH_SCHEMA)

        # Keep only links the search tool really returned, so an invented link is dropped.
        real_urls = _search_result_urls(replies)
        return [s for s in data["sources"] if s["url"] in real_urls and s["facts"]][:6]

    def _send(self, prompt, schema, purpose, tools=()):
        """Send one question. Returns a list, because a long search can pause and continue."""
        messages = [{"role": "user", "content": prompt}]
        replies = []
        for _ in range(4):
            stop_if_over_limit()
            reply = self._call_api(messages, schema, tools)
            used = reply.usage
            save_usage(
                config.CLAUDE_MODEL, purpose, used.input_tokens, used.output_tokens,
                used.server_tool_use.web_search_requests if used.server_tool_use else 0,
            )
            replies.append(reply)
            if reply.stop_reason != "pause_turn":
                break
            # "pause_turn" means: send my own reply back and I will carry on.
            messages.append({"role": "assistant", "content": reply.content})

        if reply.stop_reason == "refusal":
            raise AIError("Claude declined this topic. Try wording it differently.")
        if reply.stop_reason != "end_turn":
            raise BadOutput(f"The reply was not finished ({reply.stop_reason})")
        return replies

    def _call_api(self, messages, schema, tools):
        try:
            # Streaming avoids timeouts on long replies. We only need the final message.
            with self.client.messages.stream(
                model=config.CLAUDE_MODEL,
                max_tokens=32000,
                system=SYSTEM_RULES,
                messages=messages,
                tools=list(tools),
                output_config={
                    "effort": config.CLAUDE_EFFORT,
                    "format": {"type": "json_schema", "schema": schema},   # forces JSON
                },
            ) as stream:
                return stream.get_final_message()
        except anthropic.AuthenticationError as error:
            raise AIError("Claude rejected the API key. Check ANTHROPIC_API_KEY in .env.") from error
        except anthropic.NotFoundError as error:
            raise AIError(f"Model {config.CLAUDE_MODEL!r} was not found. Check CLAUDE_MODEL in .env.") from error
        except anthropic.RateLimitError as error:
            raise AIError("Claude's rate limit was reached. Wait a minute and try again.") from error
        except anthropic.APIStatusError as error:
            raise AIError(f"Claude API error {error.status_code}: {error.message}") from error
        except anthropic.APIConnectionError as error:
            raise AIError("Could not reach the Claude API. Check your internet connection.") from error


def _last_text(reply):
    """The JSON is in the last text block of the reply."""
    texts = [block.text for block in reply.content if block.type == "text"]
    if not texts:
        raise BadOutput("The reply was empty")
    return texts[-1]


def _search_result_urls(replies):
    urls = set()
    for reply in replies:
        for block in reply.content:
            # On an error, content is one error object instead of a list.
            if block.type == "web_search_tool_result" and isinstance(block.content, list):
                urls.update(result.url for result in block.content)
    return urls
