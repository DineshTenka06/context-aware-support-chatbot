"""Main chatbot module for the context-aware support chatbot.

Orchestrates intent classification, entity extraction, session state
management, and response generation across a stateful conversation flow.

Flow
----
GREETING → ISSUE_IDENTIFICATION → INFORMATION_GATHERING
         → SOLUTION_PROVIDING   → RESOLUTION_CONFIRMATION → CLOSING
"""

from __future__ import annotations

import uuid
from typing import Dict, Optional, Tuple

from .entity_extractor import EntityExtractor
from .intent_classifier import Intent, IntentClassifier
from .state_manager import (
    ConversationState,
    Message,
    Session,
    StateManager,
)

# ---------------------------------------------------------------------------
# Response templates
# ---------------------------------------------------------------------------

_GREETINGS = [
    "Hello! Welcome to customer support. How can I assist you today?",
    "Hi there! I'm your support assistant. What can I help you with?",
    "Welcome! I'm here to help. What brings you here today?",
]

_SOLUTIONS: Dict[Intent, str] = {
    Intent.REPORT_ISSUE: (
        "I understand you're experiencing an issue. Here are some steps that "
        "may help:\n"
        "  1. Try refreshing the page or restarting the application.\n"
        "  2. Clear your browser cache and cookies.\n"
        "  3. Ensure you're using a supported browser/device.\n"
        "If the problem persists, our technical team will investigate further."
    ),
    Intent.TRACK_ORDER: (
        "To track your order, please visit our Order Tracking page at "
        "support.example.com/track and enter your order ID. "
        "You'll receive real-time updates on your shipment status. "
        "If you've provided your order ID, I'll look it up for you now."
    ),
    Intent.BILLING: (
        "For billing enquiries, I'll review your account details. "
        "Billing discrepancies are usually resolved within 3–5 business days. "
        "If you were overcharged, we'll issue a credit or refund as appropriate."
    ),
    Intent.PASSWORD_RESET: (
        "To reset your password:\n"
        "  1. Go to the login page and click 'Forgot Password'.\n"
        "  2. Enter your registered email address.\n"
        "  3. Check your inbox for a reset link (also check spam/junk).\n"
        "  4. Follow the link and create a new password.\n"
        "The link expires in 24 hours. Let me know if you need a new one."
    ),
    Intent.REFUND: (
        "I've noted your refund request. Our refund policy allows returns "
        "within 30 days of purchase. Once your request is processed, the "
        "amount will be credited back to your original payment method within "
        "5–7 business days. I'll escalate this to our billing team."
    ),
    Intent.COMPLAINT: (
        "I sincerely apologise for the experience you've had. Your feedback "
        "is extremely important to us. I've flagged your complaint for "
        "immediate review by our quality assurance team, and a senior "
        "representative will follow up with you within 24 hours."
    ),
    Intent.GENERAL_INQUIRY: (
        "Great question! Let me find the most relevant information for you. "
        "If you need more specific details, feel free to ask and I'll do my "
        "best to help."
    ),
}

# Entity fields required before a solution can be offered (per issue intent)
_REQUIRED_ENTITIES: Dict[Intent, list] = {
    Intent.REPORT_ISSUE: ["email"],
    Intent.TRACK_ORDER: ["order_id"],
    Intent.BILLING: ["email"],
    Intent.PASSWORD_RESET: ["email"],
    Intent.REFUND: ["email", "order_id"],
    Intent.COMPLAINT: ["email"],
    Intent.GENERAL_INQUIRY: [],
}


class Chatbot:
    """Stateful customer support chatbot.

    Each conversation is identified by a ``session_id``.  If no ID is
    supplied to :meth:`respond`, a new UUID-based session is created
    automatically.
    """

    def __init__(self) -> None:
        self._classifier = IntentClassifier()
        self._extractor = EntityExtractor()
        self._state_manager = StateManager()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def respond(
        self, user_input: str, session_id: Optional[str] = None
    ) -> Dict[str, object]:
        """Process *user_input* and return a response dict.

        Returns
        -------
        dict with keys:
            session_id : str
            response   : str   – agent reply
            state      : str   – conversation state after this turn
            intent     : str   – detected intent
            entities   : dict  – entities extracted from this turn
        """
        if session_id is None:
            session_id = str(uuid.uuid4())

        session = self._state_manager.get_or_create_session(session_id)

        intent, _ = self._classifier.classify_with_confidence(user_input)
        entities = self._extractor.extract(user_input)

        # Persist entities into session memory
        session.update_entities(entities)

        # Build user message and record it
        user_msg = Message(
            role="user",
            content=user_input,
            intent=intent.value,
            entities=entities,
        )
        session.add_message(user_msg)

        # Generate agent response based on current state + intent
        response_text = self._generate_response(session, intent)

        # Record agent message
        agent_msg = Message(role="agent", content=response_text)
        session.add_message(agent_msg)

        return {
            "session_id": session_id,
            "response": response_text,
            "state": session.state.value,
            "intent": intent.value,
            "entities": entities,
        }

    def start_session(self, session_id: Optional[str] = None) -> Tuple[str, str]:
        """Create a new session and return the opening greeting.

        Returns
        -------
        tuple of (session_id, greeting_text)
        """
        if session_id is None:
            session_id = str(uuid.uuid4())
        session = self._state_manager.create_session(session_id)
        greeting = _GREETINGS[0]
        session.add_message(Message(role="agent", content=greeting))
        return session_id, greeting

    def end_session(self, session_id: str) -> None:
        """Explicitly terminate a session."""
        self._state_manager.end_session(session_id)

    def get_session(self, session_id: str) -> Optional[Session]:
        """Return the raw session object (useful for testing/inspection)."""
        return self._state_manager.get_session(session_id)

    # ------------------------------------------------------------------
    # Internal response generation
    # ------------------------------------------------------------------

    def _generate_response(self, session: Session, intent: Intent) -> str:
        state = session.state

        # ── Handle closing / gratitude at any stage ──────────────────────
        if intent == Intent.CLOSING:
            self._state_manager.transition(session, ConversationState.CLOSING)
            return (
                "Thank you for contacting us! It was my pleasure to assist "
                "you today. Have a wonderful day! 😊"
            )

        if intent == Intent.GRATITUDE:
            if state in (
                ConversationState.RESOLUTION_CONFIRMATION,
                ConversationState.SOLUTION_PROVIDING,
            ):
                self._state_manager.transition(
                    session, ConversationState.CLOSING
                )
                return (
                    "You're very welcome! I'm glad I could help. "
                    "Is there anything else before you go?"
                )
            return (
                "You're welcome! I'm happy to help. "
                "Is there anything else I can assist you with?"
            )

        if intent == Intent.CONFIRMATION:
            if state == ConversationState.SOLUTION_PROVIDING:
                # User is agreeing that the solution worked before the agent
                # even asked – transition directly to CLOSING.
                self._state_manager.transition(
                    session, ConversationState.CLOSING
                )
                return (
                    "Wonderful! I'm glad that helped. "
                    "Don't hesitate to reach out if you need anything else. "
                    "Have a great day! 👋"
                )

        # ── GREETING state ────────────────────────────────────────────────
        if state == ConversationState.GREETING:
            if intent == Intent.GREETING:
                self._state_manager.transition(
                    session, ConversationState.ISSUE_IDENTIFICATION
                )
                return (
                    "Hello! It's great to meet you. "
                    "Could you please describe what you need help with today?"
                )
            # User jumped straight to an issue without greeting
            self._state_manager.transition(
                session, ConversationState.ISSUE_IDENTIFICATION
            )
            return self._handle_issue_identification(session, intent)

        # ── ISSUE_IDENTIFICATION state ────────────────────────────────────
        if state == ConversationState.ISSUE_IDENTIFICATION:
            return self._handle_issue_identification(session, intent)

        # ── INFORMATION_GATHERING state ───────────────────────────────────
        if state == ConversationState.INFORMATION_GATHERING:
            return self._handle_information_gathering(session, intent)

        # ── SOLUTION_PROVIDING state ──────────────────────────────────────
        if state == ConversationState.SOLUTION_PROVIDING:
            return self._handle_solution_providing(session, intent)

        # ── RESOLUTION_CONFIRMATION state ─────────────────────────────────
        if state == ConversationState.RESOLUTION_CONFIRMATION:
            return self._handle_resolution_confirmation(session, intent)

        # ── CLOSING state ─────────────────────────────────────────────────
        if state == ConversationState.CLOSING:
            return (
                "Your session has ended. Please start a new chat if you need "
                "further assistance. Goodbye! 👋"
            )

        return "I'm not sure how to help with that. Could you rephrase?"

    # ------------------------------------------------------------------
    # State handlers
    # ------------------------------------------------------------------

    def _handle_issue_identification(
        self, session: Session, intent: Intent
    ) -> str:
        if intent == Intent.GREETING:
            # Repeated greeting – stay in state, prompt again
            return "Hi again! What issue can I help you with today?"

        if intent == Intent.GENERAL_INQUIRY:
            session.identified_issue = intent.value
            self._state_manager.transition(
                session, ConversationState.SOLUTION_PROVIDING
            )
            return _SOLUTIONS[Intent.GENERAL_INQUIRY]

        if intent in _REQUIRED_ENTITIES:
            session.identified_issue = intent.value
            required = _REQUIRED_ENTITIES[intent]
            missing = session.missing_entities(required)
            if missing:
                self._state_manager.transition(
                    session, ConversationState.INFORMATION_GATHERING
                )
                return self._ask_for_entities(missing, intent)
            # All entities already available → jump to solution
            self._state_manager.transition(
                session, ConversationState.SOLUTION_PROVIDING
            )
            return self._build_solution(intent, session)

        # Fallback: ask the user to clarify
        return (
            "I'd like to help! Could you give me a bit more detail about "
            "what you're experiencing?"
        )

    def _handle_information_gathering(
        self, session: Session, intent: Intent
    ) -> str:
        # Check whether we now have all required entities
        issue_intent = Intent(session.identified_issue) if session.identified_issue else Intent.GENERAL_INQUIRY
        required = _REQUIRED_ENTITIES.get(issue_intent, [])
        missing = session.missing_entities(required)

        if not missing:
            self._state_manager.transition(
                session, ConversationState.SOLUTION_PROVIDING
            )
            return self._build_solution(issue_intent, session)

        session.info_attempts += 1
        if session.info_attempts >= 3:
            # Give up gathering – offer generic help
            self._state_manager.transition(
                session, ConversationState.SOLUTION_PROVIDING
            )
            session.info_attempts = 0
            return self._build_solution(issue_intent, session)

        return self._ask_for_entities(missing, issue_intent)

    def _handle_solution_providing(
        self, session: Session, intent: Intent
    ) -> str:
        session.solution_offered = True
        self._state_manager.transition(
            session, ConversationState.RESOLUTION_CONFIRMATION
        )
        issue_intent = (
            Intent(session.identified_issue)
            if session.identified_issue
            else intent
        )
        solution = _SOLUTIONS.get(issue_intent, _SOLUTIONS[Intent.GENERAL_INQUIRY])
        return (
            f"{solution}\n\n"
            "Does this resolve your issue, or is there anything else "
            "I can help you with?"
        )

    def _handle_resolution_confirmation(
        self, session: Session, intent: Intent
    ) -> str:
        if intent == Intent.CONFIRMATION:
            self._state_manager.transition(
                session, ConversationState.CLOSING
            )
            return (
                "Wonderful! I'm glad that helped. "
                "Don't hesitate to reach out if you need anything else. "
                "Have a great day! 👋"
            )
        if intent in (
            Intent.REPORT_ISSUE,
            Intent.TRACK_ORDER,
            Intent.BILLING,
            Intent.PASSWORD_RESET,
            Intent.REFUND,
            Intent.COMPLAINT,
        ):
            # New issue raised during confirmation
            session.identified_issue = intent.value
            session.info_attempts = 0
            required = _REQUIRED_ENTITIES.get(intent, [])
            missing = session.missing_entities(required)
            if missing:
                self._state_manager.transition(
                    session, ConversationState.INFORMATION_GATHERING
                )
                return (
                    "No problem – let's address that too. "
                    + self._ask_for_entities(missing, intent)
                )
            self._state_manager.transition(
                session, ConversationState.SOLUTION_PROVIDING
            )
            return self._build_solution(intent, session)

        return (
            "I'm sorry to hear that didn't fully resolve the issue. "
            "Could you tell me more about what's still not working? "
            "I'll do my best to find a better solution."
        )

    # ------------------------------------------------------------------
    # Utility helpers
    # ------------------------------------------------------------------

    def _ask_for_entities(self, missing: list, intent: Intent) -> str:
        prompts = {
            "email": "Could you please provide your registered email address?",
            "phone": "Could you please provide your phone number?",
            "order_id": "Could you please provide your order ID (e.g. ORD-12345)?",
            "name": "Could you please tell me your name?",
        }
        # Ask for the first missing entity
        field = missing[0]
        context = {
            Intent.TRACK_ORDER: "so I can look up your order",
            Intent.BILLING: "so I can access your billing details",
            Intent.PASSWORD_RESET: "so I can send the reset link",
            Intent.REFUND: "so I can process your refund",
            Intent.REPORT_ISSUE: "so I can log this issue against your account",
            Intent.COMPLAINT: "so I can register your complaint",
        }
        suffix = context.get(intent, "")
        base = prompts.get(field, f"Could you provide your {field}?")
        return f"{base}" + (f" ({suffix})" if suffix else "")

    def _build_solution(self, intent: Intent, session: Session) -> str:
        solution = _SOLUTIONS.get(intent, _SOLUTIONS[Intent.GENERAL_INQUIRY])
        # Personalise with name if known
        name = session.entities.get("name")
        prefix = f"Of course, {name}! " if name else ""
        # Append order ID context for tracking
        if intent == Intent.TRACK_ORDER and session.entities.get("order_id"):
            oid = session.entities["order_id"]
            return (
                f"{prefix}I found order **{oid}**. {solution}"
            )
        return f"{prefix}{solution}"
