"""
Intent Recognition Module for the Conversational Chatbot

This module identifies the user's intent from their messages using pattern matching
and simple NLP techniques. It categorizes user inputs into predefined intents.
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class IntentType(Enum):
    """Enumeration of supported intents"""
    GREETING = "greeting"
    REPORT_ISSUE = "report_issue"
    TRACK_ORDER = "track_order"
    BILLING_INQUIRY = "billing_inquiry"
    PASSWORD_RESET = "password_reset"
    REFUND_REQUEST = "refund_request"
    GENERAL_QUESTION = "general_question"
    COMPLAINT = "complaint"
    GRATITUDE = "gratitude"
    CLOSING = "closing"
    UNKNOWN = "unknown"


@dataclass
class IntentResult:
    """Result of intent recognition"""
    intent: IntentType
    confidence: float
    entities: Dict[str, str]


class IntentRecognizer:
    """
    Recognizes user intent from natural language input.
    Uses pattern matching and keyword detection.
    """
    
    def __init__(self):
        self.intent_patterns = self._initialize_patterns()
        self.entity_extractors = self._initialize_entity_extractors()
    
    def _initialize_patterns(self) -> Dict[IntentType, List[str]]:
        """Initialize keyword patterns for each intent"""
        return {
            IntentType.GREETING: [
                r"\bhello\b|\bhi\b|\bhey\b|\bgreetings\b",
                r"\byou\s+there\b|\bwhat's up\b|\bwassup\b"
            ],
            IntentType.REPORT_ISSUE: [
                r"\bproblem\b|\bissue\b|\berror\b|\bnot\s+working\b",
                r"\bbroken\b|\bcrashed\b|\bnot\s+\w+\b|\bwrong\b",
                r"\bhelp\b.*\b(me|with)\b"
            ],
            IntentType.TRACK_ORDER: [
                r"\btrack\b|\bwhere\b.*\b(my|order|package)\b",
                r"\bstatus\b|\b(shipping|delivery)\b",
                r"\border\s+\w*\s+(arrived|here|delayed)\b"
            ],
            IntentType.BILLING_INQUIRY: [
                r"\bcharge\b|\bbilled\b|\bcost\b|\binvoice\b",
                r"\bprice\b|\bpay\b|\bpayment\b|\brefund\b",
                r"\b(why|what)\s+(was|is|did)\s+(i\s+)?.*\s+(charged|billed)\b"
            ],
            IntentType.PASSWORD_RESET: [
                r"\breset\b.*\bpassword\b|\bforgot\b.*\bpassword\b",
                r"\bcan't\s+log\s+in\b|\bcannot\s+access\b",
                r"\bpassword\b.*\b(reset|change|forgot)\b"
            ],
            IntentType.REFUND_REQUEST: [
                r"\brefund\b|\bmoney\s+back\b|\breturn\b",
                r"\bwant\s+refund\b|\brequest\s+refund\b|\bapply\s+refund\b"
            ],
            IntentType.COMPLAINT: [
                r"\btired\b|\bdisgusted\b|\bunacceptable\b|\bterrible\b",
                r"\bnever\b.*\bagain\b|\bworse\b.*\bserver\b"
            ],
            IntentType.GRATITUDE: [
                r"\bthank\s+you\b|\bthanks\b|\bappreciate\b",
                r"\bgreat\b|\bawesome\b|\bexcellent\b.*\b(help|support|service)\b"
            ],
            IntentType.CLOSING: [
                r"\bbye\b|\bgoodbye\b|\bsee\s+you\b|\bfarewell\b",
                r"\b(that's|that\s+is)\s+all\b|\bdone\b"
            ]
        }
    
    def _initialize_entity_extractors(self) -> Dict[str, str]:
        """Initialize patterns for entity extraction"""
        return {
            "email": r"[\w\.-]+@[\w\.-]+\.\w+",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            "order_id": r"\b(#|ord)?\d{6,12}\b",
            "name": r"\bmy\s+name\s+is\s+(\w+)|i'?m\s+(\w+)\b"
        }
    
    def recognize_intent(self, user_input: str) -> IntentResult:
        """
        Recognize the intent from user input.
        Returns the most likely intent with confidence score.
        """
        user_input_lower = user_input.lower()
        intent_scores = {}
        
        # Score all intents based on keyword matching
        for intent_type, patterns in self.intent_patterns.items():
            score = 0
            matches = 0
            
            for pattern in patterns:
                if self._pattern_matches(pattern, user_input_lower):
                    matches += 1
                    score += 1.0 / len(patterns)
            
            if matches > 0:
                intent_scores[intent_type] = score
        
        # Select intent with highest score
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            confidence = intent_scores[best_intent]
        else:
            best_intent = IntentType.UNKNOWN
            confidence = 0.0
        
        # Extract entities
        entities = self._extract_entities(user_input)
        
        return IntentResult(
            intent=best_intent,
            confidence=confidence,
            entities=entities
        )
    
    def _pattern_matches(self, pattern: str, text: str) -> bool:
        """Check if a regex pattern matches the text"""
        import re
        try:
            return bool(re.search(pattern, text))
        except:
            return False
    
    def _extract_entities(self, user_input: str) -> Dict[str, str]:
        """Extract entities from user input"""
        import re
        entities = {}
        
        for entity_type, pattern in self.entity_extractors.items():
            try:
                match = re.search(pattern, user_input, re.IGNORECASE)
                if match:
                    entities[entity_type] = match.group(0)
            except:
                pass
        
        return entities
    
    def get_intent_category(self, intent: IntentType) -> str:
        """Categorize intent into broader categories"""
        categories = {
            IntentType.GREETING: "interaction",
            IntentType.CLOSING: "interaction",
            IntentType.REPORT_ISSUE: "support",
            IntentType.TRACK_ORDER: "order",
            IntentType.BILLING_INQUIRY: "account",
            IntentType.PASSWORD_RESET: "account",
            IntentType.REFUND_REQUEST: "order",
            IntentType.GENERAL_QUESTION: "info",
            IntentType.COMPLAINT: "support",
            IntentType.GRATITUDE: "interaction",
            IntentType.UNKNOWN: "unknown"
        }
        return categories.get(intent, "unknown")
