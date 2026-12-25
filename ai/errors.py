class AIError(Exception):
    """The AI cannot be used (bad key, no internet, limit reached). Stops the whole job."""


class BadOutput(Exception):
    """The AI answered, but the answer was not usable. We retry once."""
