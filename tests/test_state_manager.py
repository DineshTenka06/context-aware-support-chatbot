"""Tests for StateManager and Session."""

import pytest
from chatbot.state_manager import ConversationState, Message, Session, StateManager


@pytest.fixture
def manager():
    return StateManager()


# ── Session lifecycle ─────────────────────────────────────────────────────────

def test_create_session(manager):
    session = manager.create_session("s1")
    assert session.session_id == "s1"
    assert session.state == ConversationState.GREETING


def test_get_session(manager):
    manager.create_session("s2")
    session = manager.get_session("s2")
    assert session is not None
    assert session.session_id == "s2"


def test_get_session_missing(manager):
    assert manager.get_session("nonexistent") is None


def test_get_or_create_existing(manager):
    s = manager.create_session("s3")
    s2 = manager.get_or_create_session("s3")
    assert s is s2  # same object


def test_get_or_create_new(manager):
    s = manager.get_or_create_session("brand_new")
    assert s.session_id == "brand_new"


def test_end_session(manager):
    manager.create_session("s4")
    manager.end_session("s4")
    assert manager.get_session("s4") is None


def test_active_sessions(manager):
    manager.create_session("a")
    manager.create_session("b")
    active = manager.active_sessions()
    assert "a" in active
    assert "b" in active


# ── State transitions ─────────────────────────────────────────────────────────

def test_transition(manager):
    session = manager.create_session("t1")
    StateManager.transition(session, ConversationState.ISSUE_IDENTIFICATION)
    assert session.state == ConversationState.ISSUE_IDENTIFICATION


def test_full_state_flow(manager):
    session = manager.create_session("flow")
    states = [
        ConversationState.ISSUE_IDENTIFICATION,
        ConversationState.INFORMATION_GATHERING,
        ConversationState.SOLUTION_PROVIDING,
        ConversationState.RESOLUTION_CONFIRMATION,
        ConversationState.CLOSING,
    ]
    for state in states:
        StateManager.transition(session, state)
        assert session.state == state


# ── Entity management ─────────────────────────────────────────────────────────

def test_update_entities_merges(manager):
    session = manager.create_session("e1")
    session.update_entities({"email": "a@b.com", "phone": None})
    assert session.entities["email"] == "a@b.com"
    assert session.entities["phone"] is None


def test_update_entities_does_not_overwrite_with_none(manager):
    session = manager.create_session("e2")
    session.update_entities({"email": "existing@b.com"})
    session.update_entities({"email": None})
    assert session.entities["email"] == "existing@b.com"


def test_missing_entities(manager):
    session = manager.create_session("e3")
    missing = session.missing_entities(["email", "order_id"])
    assert "email" in missing
    assert "order_id" in missing


def test_missing_entities_none_after_fill(manager):
    session = manager.create_session("e4")
    session.update_entities({"email": "x@y.com", "order_id": "ORD-1"})
    missing = session.missing_entities(["email", "order_id"])
    assert missing == []


# ── History helpers ───────────────────────────────────────────────────────────

def test_add_and_retrieve_message(manager):
    session = manager.create_session("h1")
    msg = Message(role="user", content="Hello")
    session.add_message(msg)
    assert session.last_user_message() is msg


def test_last_agent_message(manager):
    session = manager.create_session("h2")
    session.add_message(Message(role="agent", content="Hi!"))
    session.add_message(Message(role="user", content="Bye"))
    last = session.last_agent_message()
    assert last.content == "Hi!"


def test_turn_count(manager):
    session = manager.create_session("h3")
    assert session.turn_count() == 0
    session.add_message(Message(role="user", content="msg1"))
    session.add_message(Message(role="agent", content="reply1"))
    session.add_message(Message(role="user", content="msg2"))
    assert session.turn_count() == 2


def test_last_user_message_none_when_empty(manager):
    session = manager.create_session("h4")
    assert session.last_user_message() is None
