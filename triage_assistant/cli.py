"""Interactive command-line chat.

Run:  python -m triage_assistant.cli
Commands: /state (show dialogue state), /outage (next mock-service call fails),
          /bookings (list stored tokens), /reset, /quit
"""
from __future__ import annotations

import json

from . import config
from .dialogue import DialogueManager


def main() -> None:
    dm = DialogueManager(log_dir=config.LOG_DIR)
    print(f"[session {dm.state.session_id} | today = {config.today().isoformat()}]")
    print("Bot:", dm.greet())
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return
        if not text:
            continue
        if text == "/quit":
            return
        if text == "/state":
            print(dm.state.to_json())
            continue
        if text == "/outage":
            dm.service.simulate_outage(1)
            print("[next mock OPD service call will fail]")
            continue
        if text == "/bookings":
            print(json.dumps(dm.service._load_bookings(), indent=2))
            continue
        if text == "/reset":
            text = "start over"
        print("Bot:", dm.handle(text))


if __name__ == "__main__":
    main()
