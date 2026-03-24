"""Integration tests for the Chatbot class – full conversation flows."""

import pytest
from chatbot import Chatbot
from chatbot.state_manager import ConversationState


@pytest.fixture
def bot():
    return Chatbot()


# ── start_session ─────────────────────────────────────────────────────────────

def test_start_session_returns_greeting(bot):
    sid, greeting = bot.start_session()
    assert sid is not None
    assert len(greeting) > 0


def test_start_session_custom_id(bot):
    sid, _ = bot.start_session(session_id="custom-123")
    assert sid == "custom-123"


def test_start_session_creates_session(bot):
    sid, _ = bot.start_session()
    session = bot.get_session(sid)
    assert session is not None


# ── respond creates session automatically ─────────────────────────────────────

def test_respond_creates_session(bot):
    result = bot.respond("Hello")
    assert "session_id" in result
    assert "response" in result
    assert "state" in result
    assert "intent" in result
    assert "entities" in result


# ── GREETING → ISSUE_IDENTIFICATION ──────────────────────────────────────────

def test_greeting_transitions_to_issue_id(bot):
    sid, _ = bot.start_session()
    result = bot.respond("Hello", session_id=sid)
    assert result["state"] == ConversationState.ISSUE_IDENTIFICATION.value


# ── Password reset full flow ──────────────────────────────────────────────────

def test_password_reset_flow(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("I forgot my password", session_id=sid)
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value

    r = bot.respond("My email is test@example.com", session_id=sid)
    assert r["state"] == ConversationState.SOLUTION_PROVIDING.value
    assert "password" in r["response"].lower() or "reset" in r["response"].lower()

    r = bot.respond("Yes that worked, thank you", session_id=sid)
    assert r["state"] == ConversationState.CLOSING.value


# ── Track order full flow ─────────────────────────────────────────────────────

def test_track_order_flow(bot):
    sid, _ = bot.start_session()
    bot.respond("Hi", session_id=sid)
    r = bot.respond("Where is my order?", session_id=sid)
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value

    r = bot.respond("My order ID is ORD-12345", session_id=sid)
    assert r["state"] == ConversationState.SOLUTION_PROVIDING.value
    assert "ORD-12345" in r["response"]

    r = bot.respond("Thanks!", session_id=sid)
    assert r["state"] == ConversationState.CLOSING.value


# ── Billing flow ──────────────────────────────────────────────────────────────

def test_billing_flow(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("I was overcharged on my invoice", session_id=sid)
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value

    r = bot.respond("billing@example.com", session_id=sid)
    assert r["state"] == ConversationState.SOLUTION_PROVIDING.value


# ── Refund flow ───────────────────────────────────────────────────────────────

def test_refund_requires_email_and_order(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("I want a refund", session_id=sid)
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value

    r = bot.respond("My email is refund@test.com", session_id=sid)
    # Still needs order_id
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value

    r = bot.respond("Order ORD-55555", session_id=sid)
    assert r["state"] == ConversationState.SOLUTION_PROVIDING.value


# ── Complaint flow ────────────────────────────────────────────────────────────

def test_complaint_flow(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("I am very unhappy and dissatisfied with the service", session_id=sid)
    assert r["state"] == ConversationState.INFORMATION_GATHERING.value


# ── Closing at any stage ──────────────────────────────────────────────────────

def test_closing_mid_session(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("Goodbye", session_id=sid)
    assert r["state"] == ConversationState.CLOSING.value


# ── Gratitude ─────────────────────────────────────────────────────────────────

def test_gratitude_during_session(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    r = bot.respond("Thank you so much for your help!", session_id=sid)
    assert "welcome" in r["response"].lower() or "glad" in r["response"].lower()


# ── Entity persistence across turns ──────────────────────────────────────────

def test_entity_persistence(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    bot.respond("I need help with my order", session_id=sid)
    bot.respond("My email is persist@test.com", session_id=sid)

    session = bot.get_session(sid)
    assert session.entities["email"] == "persist@test.com"


# ── Session history grows ─────────────────────────────────────────────────────

def test_history_grows_per_turn(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    bot.respond("I have a billing issue", session_id=sid)

    session = bot.get_session(sid)
    # start_session adds 1 agent message, each respond adds 1 user + 1 agent
    assert len(session.history) >= 5


# ── Direct issue without greeting ────────────────────────────────────────────

def test_direct_issue_no_greeting(bot):
    sid, _ = bot.start_session()
    r = bot.respond("I can't log in to my account", session_id=sid)
    # Should handle immediately without requiring a greeting first
    assert r["state"] in (
        ConversationState.INFORMATION_GATHERING.value,
        ConversationState.SOLUTION_PROVIDING.value,
        ConversationState.ISSUE_IDENTIFICATION.value,
    )


# ── Multiple sessions are independent ────────────────────────────────────────

def test_independent_sessions(bot):
    sid1, _ = bot.start_session()
    sid2, _ = bot.start_session()

    bot.respond("I have a billing issue", session_id=sid1)
    bot.respond("billing@session1.com", session_id=sid1)

    # Session 2 should not have session 1's email
    session2 = bot.get_session(sid2)
    assert session2.entities["email"] is None


# ── end_session ───────────────────────────────────────────────────────────────

def test_end_session(bot):
    sid, _ = bot.start_session()
    bot.end_session(sid)
    assert bot.get_session(sid) is None


# ── Resolution confirmation + new issue ──────────────────────────────────────

def test_new_issue_at_confirmation_stage(bot):
    sid, _ = bot.start_session()
    bot.respond("Hello", session_id=sid)
    bot.respond("I forgot my password", session_id=sid)
    bot.respond("user@test.com", session_id=sid)
    # Now in SOLUTION_PROVIDING; respond with a new issue instead of confirming
    r = bot.respond("Actually I also have a billing question", session_id=sid)
    # Should handle the new issue
    assert r["state"] in (
        ConversationState.INFORMATION_GATHERING.value,
        ConversationState.SOLUTION_PROVIDING.value,
        ConversationState.RESOLUTION_CONFIRMATION.value,
    )
