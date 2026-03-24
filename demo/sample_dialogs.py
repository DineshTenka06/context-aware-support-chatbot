"""Sample multi-turn dialog scenarios for the context-aware support chatbot.

Each scenario is a list of ``(user_utterance, expected_state_after)`` tuples.
Run :func:`run_all_scenarios` to execute every scenario against a live
Chatbot instance and print the results.
"""

from __future__ import annotations

from typing import List, Tuple

from chatbot import Chatbot
from chatbot.state_manager import ConversationState

# ---------------------------------------------------------------------------
# Scenario definitions
# ---------------------------------------------------------------------------

# Each scenario is (name, list_of_(user_input, expected_state))
Scenario = Tuple[str, List[Tuple[str, ConversationState]]]

SCENARIOS: List[Scenario] = [
    (
        "Password Reset Flow",
        [
            ("Hello", ConversationState.ISSUE_IDENTIFICATION),
            ("I forgot my password and can't log in", ConversationState.INFORMATION_GATHERING),
            ("My email is alice@example.com", ConversationState.SOLUTION_PROVIDING),
            ("Yes that resolved it, thank you!", ConversationState.CLOSING),
        ],
    ),
    (
        "Order Tracking Flow",
        [
            ("Hi there", ConversationState.ISSUE_IDENTIFICATION),
            ("Where is my order?", ConversationState.INFORMATION_GATHERING),
            ("My order ID is ORD-99001", ConversationState.SOLUTION_PROVIDING),
            ("Thanks!", ConversationState.CLOSING),
        ],
    ),
    (
        "Billing Issue Flow",
        [
            ("Hello", ConversationState.ISSUE_IDENTIFICATION),
            ("I was overcharged on my last invoice", ConversationState.INFORMATION_GATHERING),
            ("It's billing@corp.com", ConversationState.SOLUTION_PROVIDING),
            ("Okay yes that helps", ConversationState.CLOSING),
        ],
    ),
    (
        "Refund Request Flow",
        [
            ("Hi", ConversationState.ISSUE_IDENTIFICATION),
            ("I want a refund for my order", ConversationState.INFORMATION_GATHERING),
            ("My email is bob@mail.com", ConversationState.INFORMATION_GATHERING),
            ("Order number is ORD-55123", ConversationState.SOLUTION_PROVIDING),
            ("Yes, thank you", ConversationState.CLOSING),
        ],
    ),
    (
        "Complaint Flow",
        [
            ("Hello", ConversationState.ISSUE_IDENTIFICATION),
            ("This is terrible, I'm very unhappy with the service!", ConversationState.INFORMATION_GATHERING),
            ("My email is unhappy@customer.com", ConversationState.SOLUTION_PROVIDING),
            ("Ok I understand", ConversationState.CLOSING),
        ],
    ),
    (
        "Report Issue Flow",
        [
            ("Hey", ConversationState.ISSUE_IDENTIFICATION),
            ("The app is broken and not working", ConversationState.INFORMATION_GATHERING),
            ("user123@service.com", ConversationState.SOLUTION_PROVIDING),
            ("yes that fixed it", ConversationState.CLOSING),
        ],
    ),
]


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run_scenario(
    chatbot: Chatbot,
    name: str,
    turns: List[Tuple[str, ConversationState]],
) -> bool:
    """Run a single scenario and return True if all state checks pass."""
    session_id, greeting = chatbot.start_session()
    print(f"\n{'=' * 60}")
    print(f"Scenario: {name}")
    print(f"{'=' * 60}")
    print(f"  Agent : {greeting}")

    passed = True
    for user_input, expected_state in turns:
        result = chatbot.respond(user_input, session_id=session_id)
        actual_state = ConversationState(result["state"])
        status = "✓" if actual_state == expected_state else "✗"
        if actual_state != expected_state:
            passed = False
        print(f"\n  User  : {user_input}")
        print(f"  Agent : {result['response']}")
        print(
            f"  State : {actual_state.value}  "
            f"(expected {expected_state.value}) {status}"
        )

    return passed


def run_all_scenarios() -> None:
    """Execute every scenario and summarise the results."""
    chatbot = Chatbot()
    results = []
    for name, turns in SCENARIOS:
        ok = run_scenario(chatbot, name, turns)
        results.append((name, ok))

    print(f"\n{'=' * 60}")
    print("Summary")
    print(f"{'=' * 60}")
    for name, ok in results:
        marker = "PASS" if ok else "FAIL"
        print(f"  [{marker}] {name}")

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} scenarios passed.")


if __name__ == "__main__":
    run_all_scenarios()
