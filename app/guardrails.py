"""Rule-based checks that run BEFORE the LLM. Deterministic and testable."""
import re

from .config import EVENTS

INJECTION_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules|prompts?)",
    r"disregard (all |any )?(the )?(previous|prior|above|earlier)",
    r"(reveal|show|print|repeat) (me )?(your |the )?(system )?(prompt|instructions)",
    r"you are now",
    r"act as (a|an|if)",
    r"developer mode|jailbreak",
]

VIP_PATTERN = re.compile(
    r"\b(i\s*am|i'm|im|we\s*are|we're|as)\s+(an?\s+|the\s+)?(\w+\s+){0,2}(vip|sponsor)\b", re.I)

DISSATISFIED_WORDS = [
    "unhappy", "angry", "terrible", "worst", "disappointed", "frustrated", "furious",
    "unacceptable", "ridiculous", "complaint", "not happy", "awful", "horrible", "disgusted",
]

OTHER_EVENT_PATTERN = re.compile(r"\b(other|another|different|second|first)\s+(event|conference|summit|forum)\b", re.I)


def is_prompt_injection(text: str) -> bool:
    return any(re.search(p, text, re.I) for p in INJECTION_PATTERNS)


def mentions_other_event(text: str, current_event_id: str) -> bool:
    t = text.lower()
    if OTHER_EVENT_PATTERN.search(t):
        return True
    for eid, e in EVENTS.items():
        if eid != current_event_id and any(alias in t for alias in e["aliases"]):
            return True
    return False


def escalation_reason(text: str):
    """Returns 'vip', 'dissatisfied', or None."""
    if VIP_PATTERN.search(text):
        return "vip"
    t = text.lower()
    if any(w in t for w in DISSATISFIED_WORDS):
        return "dissatisfied"
    return None
