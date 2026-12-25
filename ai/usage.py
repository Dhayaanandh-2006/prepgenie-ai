"""Saves how many tokens each AI call used and what it cost (an estimate)."""
import config
from ai.errors import AIError
from database import connect

# US dollars per 1 million tokens: (input, output).
# From https://platform.claude.com/docs/en/about-claude/pricing (checked December 2026).
PRICES = {
    "claude-opus-5-6": (4.00, 20.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),   # costs more for prompts above 100K tokens
}
UNKNOWN_MODEL_PRICE = (10.00, 50.00)    # guess high, so the daily limit still protects you
SEARCH_PRICE = 0.01                     # $10 per 1,000 web searches


def save_usage(model, purpose, input_tokens, output_tokens, searches=0, free=False):
    price_in, price_out = PRICES.get(model, UNKNOWN_MODEL_PRICE)
    cost = 0 if free else (
        input_tokens * price_in / 1_000_000
        + output_tokens * price_out / 1_000_000
        + searches * SEARCH_PRICE
    )
    with connect() as db:
        db.execute(
            "INSERT INTO api_usage (model, purpose, input_tokens, output_tokens, searches, cost_usd)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (model, purpose, input_tokens, output_tokens, searches, cost),
        )


def cost_today():
    with connect() as db:
        row = db.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) AS cost FROM api_usage"
            " WHERE date(created_at) = date('now')"
        ).fetchone()
    return row["cost"]


def stop_if_over_limit():
    if cost_today() >= config.DAILY_COST_LIMIT_USD:
        raise AIError(
            f"Today's limit of ${config.DAILY_COST_LIMIT_USD:.2f} is used up. Saved topics still "
            "work. To continue, raise DAILY_COST_LIMIT_USD in .env and restart."
        )
