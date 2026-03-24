"""Entity extractor for the context-aware support chatbot.

Extracts four entity types from raw text:
  - email      : e.g. user@example.com
  - phone      : e.g. +1-800-555-0199 / (800) 555 0199 / 8005550199
  - order_id   : e.g. ORD-12345 / ORDER-98765 / #54321
  - name       : e.g. "My name is Alice" / "I am Bob Smith"
"""

import re
from typing import Dict, Optional

# ---------------------------------------------------------------------------
# Compiled patterns
# ---------------------------------------------------------------------------

_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"
)

_PHONE_RE = re.compile(
    r"(?:\+?1[\s\-.]?)?"           # optional country code
    r"(?:\(?\d{3}\)?[\s\-.]?)"     # area code
    r"\d{3}[\s\-.]?\d{4}\b"        # subscriber number
)

_ORDER_ID_RE = re.compile(
    r"(?:ORD(?:ER)?[-_]?\d+|#\d{4,})",
    re.IGNORECASE,
)

# Matches "my name is X Y", "I am X Y", "I'm X Y", "call me X".
# The prefix is matched case-insensitively via explicit variants; the capture
# group uses strict [A-Z][a-z]+ so that only title-cased words are captured
# and conjunctions like "and" are not included.
_NAME_RE = re.compile(
    r"(?:[Mm]y name is|[Ii] am|[Ii]'m|[Cc]all me)\s+"
    r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)"
)


class EntityExtractor:
    """Extract structured entities from natural-language text."""

    def extract(self, text: str) -> Dict[str, Optional[str]]:
        """Return a dict with keys email, phone, order_id, name.

        Each value is the first match found (as a string) or ``None``.
        """
        entities: Dict[str, Optional[str]] = {
            "email": None,
            "phone": None,
            "order_id": None,
            "name": None,
        }

        email_match = _EMAIL_RE.search(text)
        if email_match:
            entities["email"] = email_match.group(0)

        phone_match = _PHONE_RE.search(text)
        if phone_match:
            raw_phone = phone_match.group(0).strip()
            # Require at least 10 digits to filter out short false positives
            digits = re.sub(r"\D", "", raw_phone)
            if len(digits) >= 10:
                entities["phone"] = raw_phone

        order_match = _ORDER_ID_RE.search(text)
        if order_match:
            entities["order_id"] = order_match.group(0).upper()

        name_match = _NAME_RE.search(text)
        if name_match:
            entities["name"] = name_match.group(1).strip()

        return entities

    def extract_all(self, text: str) -> Dict[str, list]:
        """Return all occurrences of each entity type as lists."""
        return {
            "email": _EMAIL_RE.findall(text),
            "phone": [
                m.group(0).strip()
                for m in _PHONE_RE.finditer(text)
                if len(re.sub(r"\D", "", m.group(0))) >= 10
            ],
            "order_id": [m.upper() for m in _ORDER_ID_RE.findall(text)],
            "name": _NAME_RE.findall(text),
        }
