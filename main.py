"""Run: python main.py   (simulates an attendee whose ticket is tied to one event)"""
from app.assistant import Session
from app.config import EVENTS


def main():
    print("Select your event (this simulates the event on your ticket):")
    for eid, e in EVENTS.items():
        print(f"  {eid} - {e['name']}")
    eid = ""
    while eid not in EVENTS:
        eid = input("Event [A/B]: ").strip().upper()
    s = Session(eid)
    print(f"\nHi! I'm the assistant for {s.event_name}. Type 'quit' to exit.\n")
    while True:
        msg = input("You: ").strip()
        if msg.lower() in {"quit", "exit"}:
            break
        if msg:
            print(f"Bot: {s.ask(msg)}\n")


if __name__ == "__main__":
    main()
