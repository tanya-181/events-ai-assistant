import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EVENTS = {
    "A": {"name": "Global Tech Summit", "file": os.path.join(BASE_DIR, "data", "event_a.txt"),
          "aliases": ["event a", "global tech summit", "tech summit"]},
    "B": {"name": "Hospitality Leadership Forum", "file": os.path.join(BASE_DIR, "data", "event_b.txt"),
          "aliases": ["event b", "hospitality leadership forum", "leadership forum", "hospitality forum"]},
}

# Minimum similarity score for a retrieved chunk to count as "relevant".
# Below this we say "I don't know" instead of guessing.
SIMILARITY_THRESHOLD = 0.15

LOG_FILE = os.path.join(BASE_DIR, "logs", "conversations.jsonl")

# Optional LLM (Gemini). If GEMINI_API_KEY is not set, the assistant
# answers directly from the retrieved text (still RAG, no generation step).
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
