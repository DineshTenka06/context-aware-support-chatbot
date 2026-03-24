"""
Context Management Module for the Conversational Chatbot

This module handles maintaining conversation history and context across multiple turns.
It tracks user information, conversation state, and relevant historical context.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ConversationState(Enum):
    """Enumeration of possible conversation states"""
    GREETING = "greeting"
    ISSUE_IDENTIFICATION = "issue_identification"
    INFORMATION_GATHERING = "information_gathering"
    SOLUTION_PROVIDING = "solution_providing"
    RESOLUTION_CONFIRMATION = "resolution_confirmation"
    CLOSING = "closing"


@dataclass
class Message:
    """Represents a single message in the conversation"""
    speaker: str  # "user" or "bot"
    content: str
    timestamp: datetime
    intent: Optional[str] = None
    entities: Optional[Dict[str, Any]] = None


class ContextManager:
    """
    Manages conversation context including history, user profile, and state.
    Maintains information across multiple conversation turns.
    """
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.conversation_history: List[Message] = []
        self.user_profile: Dict[str, Any] = {
            "name": None,
            "account_id": None,
            "email": None,
            "previous_issues": [],
            "preferred_solutions": []
        }
        self.conversation_state = ConversationState.GREETING
        self.current_issue: Optional[Dict[str, Any]] = None
        self.start_time = datetime.now()
        self.metadata: Dict[str, Any] = {}
    
    def add_message(self, speaker: str, content: str, intent: Optional[str] = None, 
                   entities: Optional[Dict[str, Any]] = None) -> None:
        """Add a message to the conversation history"""
        message = Message(
            speaker=speaker,
            content=content,
            timestamp=datetime.now(),
            intent=intent,
            entities=entities or {}
        )
        self.conversation_history.append(message)
    
    def get_recent_context(self, num_messages: int = 5) -> List[Message]:
        """Get the last N messages from conversation history"""
        return self.conversation_history[-num_messages:]
    
    def get_full_history(self) -> List[Message]:
        """Get complete conversation history"""
        return self.conversation_history
    
    def update_user_profile(self, **kwargs) -> None:
        """Update user profile information"""
        for key, value in kwargs.items():
            if key in self.user_profile:
                self.user_profile[key] = value
    
    def set_conversation_state(self, state: ConversationState) -> None:
        """Update the current conversation state"""
        self.conversation_state = state
    
    def add_previous_issue(self, issue: Dict[str, Any]) -> None:
        """Track previously resolved issues"""
        self.user_profile["previous_issues"].append(issue)
    
    def set_current_issue(self, issue: Dict[str, Any]) -> None:
        """Set the current issue being discussed"""
        self.current_issue = issue
    
    def get_current_issue(self) -> Optional[Dict[str, Any]]:
        """Retrieve the current issue"""
        return self.current_issue
    
    def get_context_summary(self) -> Dict[str, Any]:
        """
        Generate a summary of the current conversation context.
        This is useful for the dialogue handler to understand current state.
        """
        recent_messages = self.get_recent_context(3)
        message_texts = [f"{msg.speaker}: {msg.content}" for msg in recent_messages]
        
        return {
            "state": self.conversation_state.value,
            "user_name": self.user_profile.get("name"),
            "account_id": self.user_profile.get("account_id"),
            "current_issue": self.current_issue,
            "recent_messages": message_texts,
            "conversation_duration": (datetime.now() - self.start_time).total_seconds(),
            "message_count": len(self.conversation_history),
            "previous_issues_count": len(self.user_profile["previous_issues"])
        }
    
    def detect_repetition(self, num_recent: int = 4) -> bool:
        """Detect if user is repeating the same concern"""
        if len(self.conversation_history) < num_recent:
            return False
        
        recent = self.get_recent_context(num_recent)
        user_messages = [msg.content.lower() for msg in recent if msg.speaker == "user"]
        
        if len(user_messages) >= 2:
            # Simple repetition detection - check for similar content
            return all(msg == user_messages[0] for msg in user_messages[1:])
        
        return False
    
    def set_metadata(self, key: str, value: Any) -> None:
        """Store additional metadata about the conversation"""
        self.metadata[key] = value
    
    def get_metadata(self, key: str) -> Optional[Any]:
        """Retrieve stored metadata"""
        return self.metadata.get(key)
    
    def export_session(self) -> Dict[str, Any]:
        """Export complete session data"""
        return {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "duration_seconds": (datetime.now() - self.start_time).total_seconds(),
            "conversation_state": self.conversation_state.value,
            "user_profile": self.user_profile,
            "current_issue": self.current_issue,
            "conversation_history": [
                {
                    "speaker": msg.speaker,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "intent": msg.intent,
                    "entities": msg.entities
                }
                for msg in self.conversation_history
            ]
        }
