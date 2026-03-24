"""Interactive CLI demo for the context-aware support chatbot.

Run this script to start a live conversation with the chatbot:

    python -m demo.interactive_demo

Type 'quit' or 'exit' to end the session early.
"""

from __future__ import annotations

import sys

from chatbot import Chatbot


def run_interactive_demo() -> None:
    """Start an interactive support session in the terminal."""
    chatbot = Chatbot()
    session_id, greeting = chatbot.start_session()

    print("\n" + "=" * 60)
    print("  Context-Aware Support Chatbot  –  Interactive Demo")
    print("  (type 'quit' or 'exit' to end the session)")
    print("=" * 60)
    print(f"\nAgent: {greeting}\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAgent: Goodbye! Have a great day! 👋")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            result = chatbot.respond("goodbye", session_id=session_id)
            print(f"\nAgent: {result['response']}\n")
            break

        result = chatbot.respond(user_input, session_id=session_id)

        print(f"\nAgent: {result['response']}")
        print(
            f"  [state={result['state']}  intent={result['intent']}  "
            f"entities={result['entities']}]\n"
        )

        # Auto-exit when session reaches CLOSING
        if result["state"] == "CLOSING":
            print("(Session closed – start a new chat any time.)\n")
            break


if __name__ == "__main__":
    run_interactive_demo()
