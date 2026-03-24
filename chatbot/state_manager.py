"""Session state manager for the context-aware support chatbot.

Tracks the conversation state, entity memory, and message history for a
single support session.

Conversation flow
-----------------
GREETING → ISSUE_IDENTIFICATION → INFORMATION_GATHERING
         → SOLUTION_PROVIDING → RESOLUTION_CONFIRMATION → CLOSING
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class ConversationState(Enum):
    GREETING = "GREETING"
    ISSUE_IDENTIFICATION = "ISSUE_IDENTIFICATION"
    INFORMATION_GATHERING = "INFORMATION_GATHERING"
    SOLUTION_PROVIDING = "SOLUTION_PROVIDING"
    RESOLUTION_CONFIRMATION = "RESOLUTION_CONFIRMATION"
    CLOSING = "CLOSING"


@dataclass
class Message:
    """A single turn in the conversation."""

    role: str          # "user" or "agent"
    content: str
    intent: Optional[str] = None
    entities: Dict[str, Optional[str]] = field(default_factory=dict)


@dataclass
class Session:
    """All data associated with one support session."""

    session_id: str
    state: ConversationState = ConversationState.GREETING
    history: List[Message] = field(default_factory=list)
    # Accumulated entities across all turns
    entities: Dict[str, Optional[str]] = field(
        default_factory=lambda: {
            "email": None,
            "phone": None,
            "order_id": None,
            "name": None,
        }
    )
    # Track how many times the agent has asked for missing info
    info_attempts: int = 0
    # The primary issue the user reported
    identified_issue: Optional[str] = None
    # Whether a solution has been offered this session
    solution_offered: bool = False

    # ------------------------------------------------------------------
    # Entity helpers
    # ------------------------------------------------------------------

    def update_entities(self, new_entities: Dict[str, Optional[str]]) -> None:
        """Merge *new_entities* into the session's entity memory.

        Only non-None values overwrite existing entries.
        """
        for key, value in new_entities.items():
            if value is not None:
                self.entities[key] = value

    def missing_entities(self, required: List[str]) -> List[str]:
        """Return the subset of *required* entity keys that are still None."""
        return [k for k in required if not self.entities.get(k)]

    # ------------------------------------------------------------------
    # History helpers
    # ------------------------------------------------------------------

    def add_message(self, message: Message) -> None:
        self.history.append(message)

    def last_user_message(self) -> Optional[Message]:
        for msg in reversed(self.history):
            if msg.role == "user":
                return msg
        return None

    def last_agent_message(self) -> Optional[Message]:
        for msg in reversed(self.history):
            if msg.role == "agent":
                return msg
        return None

    def turn_count(self) -> int:
        """Number of user turns so far."""
        return sum(1 for m in self.history if m.role == "user")


class StateManager:
    """Manages multiple concurrent support sessions."""

    def __init__(self) -> None:
        self._sessions: Dict[str, Session] = {}

    # ------------------------------------------------------------------
    # Session lifecycle
    # ------------------------------------------------------------------

    def create_session(self, session_id: str) -> Session:
        """Create and return a new Session, overwriting any existing one."""
        session = Session(session_id=session_id)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[Session]:
        """Return the Session for *session_id*, or ``None`` if not found."""
        return self._sessions.get(session_id)

    def get_or_create_session(self, session_id: str) -> Session:
        """Return existing session or create a new one."""
        if session_id not in self._sessions:
            return self.create_session(session_id)
        return self._sessions[session_id]

    def end_session(self, session_id: str) -> None:
        """Remove the session from memory."""
        self._sessions.pop(session_id, None)

    def active_sessions(self) -> List[str]:
        """Return all active session IDs."""
        return list(self._sessions.keys())

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------

    @staticmethod
    def transition(session: Session, new_state: ConversationState) -> None:
        """Move *session* to *new_state*."""
        session.state = new_state
