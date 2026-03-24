"""
Conversational Chatbot Main Module

Integrates context management, intent recognition, and dialogue handling
to provide a fully functional customer support chatbot.
"""

import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from context_manager import ContextManager, ConversationState
from dialogue_handler import DialogueHandler
from intent_recognizer import IntentType


class ConversationalChatbot:
    """
    Main chatbot class that orchestrates multi-turn conversations with:
    - Context awareness
    - Intent recognition
    - Coherent dialogue handling
    """
    
    def __init__(self, session_id: Optional[str] = None):
        """
        Initialize the chatbot.
        
        Args:
            session_id: Optional session ID. If not provided, generates a new one.
        """
        self.session_id = session_id or str(uuid.uuid4())
        self.context = ContextManager(self.session_id)
        self.dialogue_handler = DialogueHandler()
        self.is_active = True
    
    def start_conversation(self) -> str:
        """Start a new conversation with greeting"""
        greeting = self.dialogue_handler.process_user_input(self.context, "hello")
        return greeting
    
    def chat(self, user_message: str) -> str:
        """
        Process user message and generate response.
        
        Args:
            user_message: The user's input
            
        Returns:
            The bot's response
        """
        if not self.is_active:
            return "Chat session has ended. Please start a new conversation."
        
        # Handle session termination
        if user_message.lower() in ["exit", "quit", "bye", "goodbye"]:
            self.is_active = False
            return self.dialogue_handler.process_user_input(self.context, user_message)
        
        # Process input and generate response
        response = self.dialogue_handler.process_user_input(self.context, user_message)
        
        return response
    
    def provide_context_info(self, name: str, account_id: str, email: str) -> None:
        """
        Provide user information to personalize the conversation.
        
        Args:
            name: User's name
            account_id: User's account ID
            email: User's email address
        """
        self.context.update_user_profile(
            name=name,
            account_id=account_id,
            email=email
        )
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation"""
        return self.context.get_context_summary()
    
    def get_conversation_history(self) -> str:
        """Get formatted conversation history"""
        history = self.context.get_full_history()
        formatted = "Conversation History:\n" + "=" * 50 + "\n"
        
        for msg in history:
            speaker = msg.speaker.upper()
            time = msg.timestamp.strftime("%H:%M:%S")
            formatted += f"[{time}] {speaker}: {msg.content}\n"
            
            if msg.intent:
                formatted += f"  (Intent: {msg.intent})\n"
        
        return formatted
    
    def export_session(self) -> Dict[str, Any]:
        """Export complete session data for analysis"""
        return self.context.export_session()


def create_demo_conversation() -> str:
    """
    Create a demonstration conversation showing the chatbot in action.
    """
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("John Smith", "ACC123456", "john.smith@email.com")
    
    conversation_log = ""
    
    # Start conversation
    greeting = chatbot.start_conversation()
    conversation_log += f"Bot: {greeting}\n\n"
    
    # User reports an issue
    user_msg1 = "I've been trying to place an order but I keep getting an error"
    response1 = chatbot.chat(user_msg1)
    conversation_log += f"User: {user_msg1}\nBot: {response1}\n\n"
    
    # User provides more details
    user_msg2 = "It says 'Payment failed' but my card is valid"
    response2 = chatbot.chat(user_msg2)
    conversation_log += f"User: {user_msg2}\nBot: {response2}\n\n"
    
    # User continues
    user_msg3 = "Actually, let me try again... wait, it worked! Thank you for your help!"
    response3 = chatbot.chat(user_msg3)
    conversation_log += f"User: {user_msg3}\nBot: {response3}\n\n"
    
    # Close conversation
    user_msg4 = "Bye!"
    response4 = chatbot.chat(user_msg4)
    conversation_log += f"User: {user_msg4}\nBot: {response4}\n\n"
    
    return conversation_log


if __name__ == "__main__":
    # Run demo
    demo_output = create_demo_conversation()
    print(demo_output)
