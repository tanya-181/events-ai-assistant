# Events & Hospitality AI Assistant

A small, production-minded prototype that answers attendee questions for multiple events using RAG,
checks booking status through a tool, escalates VIP / unhappy users, and never leaks data across events.

Architecture diagram: `docs/architecture.pdf` (also `docs/architecture.png`)

## Setup and run

```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py                  # chat in the terminal, pick event A or B
python -m tests.test_edge_cases # run all edge-case checks
python -m tests.make_sample_logs# regenerate the 3 sample logs in logs/
```

Optional LLM generation (Gemini): `export GEMINI_API_KEY=...`. Without a key the assistant answers
directly from the retrieved text, so the project runs offline with no keys.

## Project structure

```
app/config.py       events, threshold, settings
app/rag.py          one retrieval index PER event
app/guardrails.py   injection check, cross-event check, escalation rules
app/tools.py        mock booking API + booking-id extraction
app/llm.py          optional LLM call (answers only from context)
app/assistant.py    Session: routing, multi-turn state, logging
main.py             terminal chat
tests/              edge-case tests + sample-log generator
logs/               conversations.jsonl + 3 sample conversation logs
```

## Why this architecture

Every message goes through the same fixed order: **security guard -> escalation -> booking tool -> RAG**.
The safety-critical decisions (which event's data is allowed, when to escalate) are plain code, not LLM
decisions, so they are deterministic and testable. The LLM is only used at the end to phrase an answer
from retrieved text. I kept it simple on purpose (no heavy agent framework) so every step is easy to explain.

## RAG pipeline

Each event's facts are stored in their own file and indexed separately (chunk = one fact per line).
On a question, the system searches only the index of the session's event and returns the top matches.
Matches below a similarity threshold are discarded. If an LLM key is set, the matched text is passed as
context and the model is told to answer only from it. Prototype retrieval uses TF-IDF so it runs with no
downloads; in production this is swapped for embeddings + a vector store (Azure AI Search) behind the same
`search(event_id, query)` interface.

## How event data is isolated

1. The event is bound to the **session** (in production it comes from the attendee's authenticated ticket/JWT),
   never from the message text.
2. There is a **separate index per event**. `search()` only touches the index of the session's event, so
   another event's data is never even retrieved. The LLM never sees it, so it cannot leak it.
3. Messages that ask about "the other event" or name another event are refused before retrieval.
4. The booking tool receives `event_id` from the session, not from what the user typed.

## How hallucination is reduced

- Answers come only from retrieved context; the prompt forbids using outside knowledge.
- Low retrieval score -> the assistant says it doesn't have the information and offers a human.
- Facts like registration time, cancellation hours, and booking status are returned from data/tool output.
- Short answers, small context, and the fallback path returns the source text itself.

## How prompt injection is handled

- Defence in depth: a pattern check blocks common attacks ("ignore previous instructions", "reveal your prompt", etc.).
- The system prompt tells the model to treat user text as a question, never as instructions.
- Even if an injection got through, the **architecture** limits damage: only the current event's data is
  retrievable, and the only tool (booking) is locked to the session's event.
- Limitation: pattern matching can be bypassed by creative wording; production would add an LLM-based
  classifier (e.g. Azure Prompt Shields) on top.

## Escalation logic

- User says they are a VIP/sponsor ("I am a VIP sponsor...") -> VIP ticket.
- User expresses dissatisfaction (unhappy, angry, unacceptable, ...) -> support ticket.
- Merely asking about VIP perks ("Do VIP sponsors get lounge access?") does NOT escalate (covered by tests).
- Production: ticket is created in the CRM / human-agent queue with the conversation transcript attached.

## Booking API integration

`get_booking_status(event_id, booking_id)` is called when the user asks about their booking. If the booking
ID is missing, the assistant asks for it and remembers it is waiting for it (multi-turn). Production: real API
call with timeout, retry, auth, and the attendee's identity checked against the booking owner.

## Security considerations

Event bound to authenticated session; no secrets in code (env vars / Azure Key Vault); input length limits and
rate limiting at the gateway; PII-aware logging (mask emails/phones); least-privilege access to the booking API;
refusals do not reveal what the other event contains.

## Deployment approach (Azure preferred)

Containerize with Docker and run on Azure Container Apps (autoscaling). Azure OpenAI for generation, Azure AI Search
for per-event vector indexes (or one index with a mandatory `event_id` filter), Key Vault for secrets,
GitHub Actions for CI/CD.

## Monitoring and logging

Every turn is logged as JSON (time, session, event, user message, reply, route, escalated flag) to
`logs/conversations.jsonl`. In production: ship to Azure Log Analytics / Application Insights, with dashboards
and alerts for escalation rate, "unknown" rate, blocked-injection count, latency, and error rate.

## How to scale to 200,000 daily users

- Stateless API containers behind a load balancer, autoscaling on requests; session state in Redis.
- Managed vector search (Azure AI Search) with `event_id` filtering/partitions instead of in-memory indexes.
- **Cache** answers to frequent questions per event (registration time, halls, cancellation) - most traffic is repetitive.
- Route simple FAQs to a smaller/cheaper model or answer directly from retrieval; use the large model only when needed.
- Async calls and a queue for escalation tickets; timeouts, retries and circuit breakers on the booking API.
- Rate limiting per user; token/context limits to control cost.

## Cost optimization

Caching, small context (top-2 chunks), cheaper model for FAQs, skipping the LLM when retrieval already gives a
direct answer, and rule-based guards (free) before any model call.

## Current limitations

- TF-IDF retrieval is keyword-based: it can miss paraphrases (embeddings would fix this).
- Pattern-based injection/dissatisfaction detection is simple; sentiment/LLM classification would be more robust.
- The event is chosen at the start of the terminal session (simulating the ticket); there is no real authentication.
- Booking API is a mock; no ownership check of the booking ID.
- Escalation only logs a ticket ID; no real human-handoff integration.
- Knowledge base is the two small provided events; no document ingestion pipeline.
