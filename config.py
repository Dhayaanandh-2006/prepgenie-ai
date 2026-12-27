"""All settings in one place. Secrets come from the .env file, never from code."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

AI_PROVIDER = os.getenv("AI_PROVIDER", "claude").strip().lower()

# Option A: Claude
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-6").strip()
CLAUDE_EFFORT = os.getenv("CLAUDE_EFFORT", "medium").strip()
DAILY_COST_LIMIT_USD = float(os.getenv("DAILY_COST_LIMIT_USD", "3"))

# Option B: free
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b").strip()

# The study chat uses a big AI on the internet if there is a key (python add_smart_ai.py), for example Gemini
SMART_AI_KEY = os.getenv("SMART_AI_KEY", "").strip()
SMART_AI_URL = os.getenv("SMART_AI_URL", "https://generativelanguage.googleapis.com/v1beta/openai").rstrip("/")
SMART_AI_MODELS = [m.strip() for m in os.getenv("SMART_AI_MODEL", "gemini-3.6-flash,gemini-3.5-flash,gemini-3.5-flash-lite,gemini-flash-lite-latest").split(",") if m.strip()]      # the next one helps if the first is busy
# Without a key, or if the big AI does not answer, the chat uses this free model on the laptop. It is small, so it is fast.
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen2.5-coder:3b").strip()

# The paid Companies section. "python add_razorpay.py" fills in the two keys
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "").strip()
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "").strip()
COMPANIES_PRICE = int(os.getenv("COMPANIES_PRICE", "99"))        # rupees
COMPANIES_DAYS = int(os.getenv("COMPANIES_DAYS", "30"))

# Sign-up codes by email. "python add_mail.py" fills these in. Without them, new accounts need no code
MAIL_USER = os.getenv("MAIL_USER", "").strip()
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "").strip()
MAIL_HOST = os.getenv("MAIL_HOST", "smtp.gmail.com").strip()

# "Continue with Google". "python add_google.py" fills these in. Without them, the button is not shown
GOOGLE_ID = os.getenv("GOOGLE_ID", "").strip()
GOOGLE_SECRET = os.getenv("GOOGLE_SECRET", "").strip()

# The C and C++ compiler (see "Compiler" in README.md) and the folder it keeps its prepared files in
ZIG = os.getenv("ZIG", str(Path.home() / "prepgenie-tools" / "compilers" / "ziglang" / ("zig.exe" if os.name == "nt" else "zig")))
ZIG_CACHE = os.getenv("ZIG_CACHE", str(Path.home() / "prepgenie-tools" / "zig-cache"))

# Genie's own voice and ears for the AI interview. "python add_voice.py" installs them
VOICE_FOLDER = os.getenv("VOICE_FOLDER", str(Path.home() / "prepgenie-tools" / "voice"))
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base.en")            # "small.en" hears a little better, but is three times slower

# Limits
MAX_QUESTIONS_PER_REQUEST = int(os.getenv("MAX_QUESTIONS_PER_REQUEST", "40"))
MAX_PER_SECTION = 8
MAX_TOPIC_LENGTH = 100

DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "prepgenie.db"))
