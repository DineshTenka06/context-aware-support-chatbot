"""Intent classifier for the context-aware support chatbot.

Supports 11 intents via keyword/pattern matching:
  GREETING, REPORT_ISSUE, TRACK_ORDER, BILLING, PASSWORD_RESET,
  REFUND, COMPLAINT, GRATITUDE, CLOSING, GENERAL_INQUIRY, CONFIRMATION
"""

import re
from enum import Enum
from typing import List, Tuple


class Intent(Enum):
    GREETING = "greeting"
    REPORT_ISSUE = "report_issue"
    TRACK_ORDER = "track_order"
    BILLING = "billing"
    PASSWORD_RESET = "password_reset"
    REFUND = "refund"
    COMPLAINT = "complaint"
    GRATITUDE = "gratitude"
    CLOSING = "closing"
    GENERAL_INQUIRY = "general_inquiry"
    CONFIRMATION = "confirmation"


# Ordered list of (Intent, compiled-pattern) pairs.
# Each pattern is checked against a lower-cased, stripped version of the input.
# The first match wins.
_INTENT_PATTERNS: List[Tuple[Intent, re.Pattern]] = [
    # Greeting
    (
        Intent.GREETING,
        re.compile(
            r"\b(hello|hi|hey|good morning|good afternoon|good evening|howdy|greetings)\b"
        ),
    ),
    # Closing
    (
        Intent.CLOSING,
        re.compile(
            r"\b(bye|goodbye|see you|take care|that('?s| is) all|no more (questions|help)|"
            r"i('?m| am) done|all done|exit|quit|farewell)\b"
        ),
    ),
    # Gratitude
    (
        Intent.GRATITUDE,
        re.compile(
            r"\b(thank(s| you)|thx|appreciate( it| that| your help)?|"
            r"you('?ve| have) been (very )?helpful|great help|"
            r"that helped|that('?s| was) (very )?helpful)\b"
        ),
    ),
    # Confirmation
    (
        Intent.CONFIRMATION,
        re.compile(
            r"\b(yes|yeah|yep|yup|correct|right|sure|"
            r"exactly|confirmed|affirmative|that('?s| is) (right|correct)|"
            r"absolutely|indeed|ok(ay)?|sounds good)\b"
        ),
    ),
    # Password reset
    (
        Intent.PASSWORD_RESET,
        re.compile(
            r"\b(password|pass(word)?|forgot (my )?pass(word)?|reset (my )?pass(word)?|"
            r"can('?t| not) (log|sign) in|login issue|account access|locked out)\b"
        ),
    ),
    # Track order
    (
        Intent.TRACK_ORDER,
        re.compile(
            r"\b(track(ing)?|where('?s| is) my (order|package|shipment|delivery)|"
            r"order status|delivery status|shipment status|"
            r"when (will|does|is) (my )?(order|package|shipment) (arrive|coming|delivered)|"
            r"shipping update)\b"
        ),
    ),
    # Refund
    (
        Intent.REFUND,
        re.compile(
            r"\b(refund|money back|get (my )?money back|"
            r"return (my )?(money|payment|funds)|reimburse(ment)?|"
            r"cancel(led)? (and |my )?order|want (a |my )?refund)\b"
        ),
    ),
    # Billing
    (
        Intent.BILLING,
        re.compile(
            r"\b(bill(ing)?|invoice|charge(d)?|payment|paid|overcharged|"
            r"wrong (amount|charge)|subscription|fee|statement|receipt|"
            r"credit card|debit|transaction)\b"
        ),
    ),
    # Complaint
    (
        Intent.COMPLAINT,
        re.compile(
            r"\b(complain(t)?|unhappy|dissatisfied|disappointed|terrible|awful|horrible|"
            r"worst|unacceptable|disgusting|ridiculous|frustrated|"
            r"very (bad|poor)|really (bad|poor)|this is (bad|poor|terrible|awful)|"
            r"not (acceptable|satisfied|happy|good))\b"
        ),
    ),
    # Report issue
    (
        Intent.REPORT_ISSUE,
        re.compile(
            r"\b(issue|problem|error|bug|not work(ing)?|broken|fail(ed|ing)?|"
            r"doesn('?t| not) work|can('?t| not) (access|open|use|load|find)|"
            r"unable to|trouble (with|using)|having (a |an )?(problem|issue|trouble)|"
            r"something('?s| is) wrong)\b"
        ),
    ),
    # General inquiry (catch-all for questions)
    (
        Intent.GENERAL_INQUIRY,
        re.compile(
            r"\b(how (do|can|does|to)|what (is|are|does)|when (is|does)|"
            r"where (is|can)|why (is|does|did)|tell me|can you|could you|"
            r"do you|information|info|details|explain|help me)\b"
        ),
    ),
]


class IntentClassifier:
    """Rule-based intent classifier using keyword/pattern matching."""

    def classify(self, text: str) -> Intent:
        """Return the most likely Intent for *text*.

        Falls back to ``Intent.GENERAL_INQUIRY`` when no pattern matches.
        """
        normalised = text.lower().strip()
        for intent, pattern in _INTENT_PATTERNS:
            if pattern.search(normalised):
                return intent
        return Intent.GENERAL_INQUIRY

    def classify_with_confidence(self, text: str) -> Tuple[Intent, float]:
        """Return ``(Intent, confidence_score)`` for *text*.

        Confidence is 1.0 for a direct pattern hit, 0.5 for the fallback.
        """
        normalised = text.lower().strip()
        for intent, pattern in _INTENT_PATTERNS:
            if pattern.search(normalised):
                return intent, 1.0
        return Intent.GENERAL_INQUIRY, 0.5
