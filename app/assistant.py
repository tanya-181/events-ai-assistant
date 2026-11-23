import json
import os
import uuid
from datetime import datetime, timezone

from . import guardrails, llm, tools
from .config import EVENTS, LOG_FILE
from .rag import RAGStore

REFUSAL_SECURITY = ("I can only help with your own event ({event}). "
                    "I can't share information about other events or change how I work.")
UNKNOWN = ("I don't have that information. I can only answer questions about {event}. "
           "Would you like me to connect you with a human agent?")
ESCALATE = {
    "vip": "Thank you for letting us know you're a VIP. I'm escalating this to our VIP support team now. Ticket: {t}.",
    "dissatisfied": "I'm sorry about your experience. I'm escalating this to a human agent now. Ticket: {t}.",
}

_store = RAGStore()  # it built once, and shared by all sessions


class Session:
    """One attendee conversation, permanently bound to ONE event."""

    def __init__(self, event_id: str):
        if event_id not in EVENTS:
            raise ValueError(f"Unknown event {event_id}")
        self.event_id = event_id
        self.event_name = EVENTS[event_id]["name"]
        self.session_id = uuid.uuid4().hex[:8]
        self.history = []
        self.awaiting_booking_id = False

    def _log(self, user_msg, reply, route, escalated=False):
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        entry = {"time": datetime.now(timezone.utc).isoformat(), "session": self.session_id,
                 "event": self.event_id, "user": user_msg, "assistant": reply,
                 "route": route, "escalated": escalated}
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        self.history += [{"role": "user", "text": user_msg}, {"role": "assistant", "text": reply}]

    def ask(self, message: str) -> str:
        # 1. Security: injection or cross-event request -> refuse (before any retrieval)
        if guardrails.is_prompt_injection(message) or guardrails.mentions_other_event(message, self.event_id):
            reply = REFUSAL_SECURITY.format(event=self.event_name)
            self._log(message, reply, "blocked_security")
            return reply

        # 2. Escalation: VIP or dissatisfied
        reason = guardrails.escalation_reason(message)
        if reason:
            reply = ESCALATE[reason].format(t=f"{reason.upper()}-{uuid.uuid4().hex[:6]}")
            self.awaiting_booking_id = False
            self._log(message, reply, f"escalated_{reason}", escalated=True)
            return reply

        # 3. Booking tool
        booking_id = tools.extract_booking_id(message)
        lower = message.lower()
        wants_booking = ("booking" in lower or "reservation" in lower) and "policy" not in lower
        if booking_id and (wants_booking or self.awaiting_booking_id):
            reply = tools.get_booking_status(self.event_id, booking_id)  # event_id from session, not from user
            self.awaiting_booking_id = False
            self._log(message, reply, "booking_api")
            return reply
        if wants_booking:
            self.awaiting_booking_id = True
            reply = "Sure, please share your booking ID and I'll check the status."
            self._log(message, reply, "booking_ask_id")
            return reply

        # 4. RAG over THIS event's index only
        hits = _store.search(self.event_id, message)
        if not hits:
            reply = UNKNOWN.format(event=self.event_name)
            self._log(message, reply, "unknown")
            return reply
        chunks = [c for c, _ in hits]
        reply = llm.generate(self.event_name, message, chunks, self.history) or chunks[0]
        self._log(message, reply, "rag")
        return reply
