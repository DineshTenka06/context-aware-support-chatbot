"""
Dialogue Handler Module for the Conversational Chatbot

This module manages the conversation flow, generates appropriate responses,
and handles state transitions based on intent and context.
"""

from typing import Dict, List, Any, Optional
from context_manager import ContextManager, ConversationState
from intent_recognizer import IntentRecognizer, IntentType, IntentResult


class DialogueHandler:
    """
    Manages the dialogue flow and response generation.
    Decides what to say next based on intent, context, and conversation state.
    """
    
    def __init__(self):
        self.intent_recognizer = IntentRecognizer()
        self.response_templates = self._initialize_response_templates()
        self.state_transitions = self._initialize_state_transitions()
    
    def _initialize_response_templates(self) -> Dict[IntentType, List[str]]:
        """Initialize response templates for each intent"""
        return {
            IntentType.GREETING: [
                "Hello! Welcome to Customer Support. How can I help you today?",
                "Hi there! What seems to be the issue?",
                "Greetings! I'm here to assist. What can I do for you?"
            ],
            IntentType.REPORT_ISSUE: [
                "I'm sorry to hear you're experiencing issues. Can you provide more details?",
                "I understand there's a problem. Could you describe what's happening?",
                "Let me help you with that. What exactly is going wrong?"
            ],
            IntentType.TRACK_ORDER: [
                "I can help you track your order. Could you provide your order ID or email?",
                "To find your order status, I'll need either your order number or account email.",
                "Let me look up your order. What's your order ID?"
            ],
            IntentType.BILLING_INQUIRY: [
                "I'll help you understand the charges. Can you tell me which charge you're asking about?",
                "Let me assist you with billing. Which transaction are you concerned about?",
                "I can explain the charges. What specific billing issue can I help with?"
            ],
            IntentType.PASSWORD_RESET: [
                "I can help you reset your password. Let me verify your identity first.",
                "To reset your password, I'll need to verify your account. Can you provide your email?",
                "No problem! I'll guide you through the password reset process."
            ],
            IntentType.REFUND_REQUEST: [
                "I can help you with a refund. First, could you tell me which order this is regarding?",
                "Let me look into that for you. What's the reason for the refund request?",
                "I'll help process your refund. Can you provide the order details?"
            ],
            IntentType.COMPLAINT: [
                "I truly apologize for your experience. I want to make this right. Can you tell me more?",
                "I'm sorry you've had such a negative experience. Let's work together to resolve this.",
                "Your feedback is important. I'd like to understand what went wrong and how to fix it."
            ],
            IntentType.GRATITUDE: [
                "You're welcome! It's been my pleasure to help.",
                "Thank you for the kind words! Is there anything else I can assist with?",
                "I'm happy to help! Feel free to reach out anytime you need support."
            ],
            IntentType.CLOSING: [
                "Thank you for contacting us! Have a great day!",
                "Goodbye! Thank you for giving us the opportunity to help.",
                "Take care! We appreciate your business!"
            ],
            IntentType.UNKNOWN: [
                "I didn't quite understand that. Could you rephrase your question?",
                "I'm not sure what you're asking. Can you provide more details?",
                "Let me help! Could you clarify what you need?"
            ]
        }
    
    def _initialize_state_transitions(self) -> Dict[ConversationState, Dict[IntentType, ConversationState]]:
        """Define state transitions based on intents"""
        return {
            ConversationState.GREETING: {
                IntentType.REPORT_ISSUE: ConversationState.ISSUE_IDENTIFICATION,
                IntentType.TRACK_ORDER: ConversationState.INFORMATION_GATHERING,
                IntentType.BILLING_INQUIRY: ConversationState.INFORMATION_GATHERING,
                IntentType.PASSWORD_RESET: ConversationState.INFORMATION_GATHERING,
                IntentType.REFUND_REQUEST: ConversationState.ISSUE_IDENTIFICATION,
            },
            ConversationState.ISSUE_IDENTIFICATION: {
                IntentType.REPORT_ISSUE: ConversationState.INFORMATION_GATHERING,
                IntentType.GENERAL_QUESTION: ConversationState.INFORMATION_GATHERING,
            },
            ConversationState.INFORMATION_GATHERING: {
                IntentType.GENERAL_QUESTION: ConversationState.INFORMATION_GATHERING,
                IntentType.REPORT_ISSUE: ConversationState.SOLUTION_PROVIDING,
            },
            ConversationState.SOLUTION_PROVIDING: {
                IntentType.GENERAL_QUESTION: ConversationState.SOLUTION_PROVIDING,
                IntentType.GRATITUDE: ConversationState.RESOLUTION_CONFIRMATION,
            },
            ConversationState.RESOLUTION_CONFIRMATION: {
                IntentType.CLOSING: ConversationState.CLOSING,
                IntentType.GRATITUDE: ConversationState.CLOSING,
            }
        }
    
    def process_user_input(self, context: ContextManager, user_input: str) -> str:
        """
        Process user input and generate appropriate response.
        
        Args:
            context: The conversation context manager
            user_input: The user's message
            
        Returns:
            The bot's response
        """
        # Recognize intent
        intent_result = self.intent_recognizer.recognize_intent(user_input)
        
        # Add to context
        context.add_message("user", user_input, intent_result.intent.value, intent_result.entities)
        
        # Update conversation state if appropriate transition exists
        current_state = context.conversation_state
        if current_state in self.state_transitions:
            if intent_result.intent in self.state_transitions[current_state]:
                new_state = self.state_transitions[current_state][intent_result.intent]
                context.set_conversation_state(new_state)
        
        # Generate response
        response = self._generate_response(context, intent_result)
        
        # Add bot response to context
        context.add_message("bot", response)
        
        return response
    
    def _generate_response(self, context: ContextManager, intent_result: IntentResult) -> str:
        """Generate an appropriate response based on intent and context"""
        
        # Handle special cases
        if context.detect_repetition():
            return "It seems we're going in circles. Let me escalate this to a specialized team. Can you hold?"
        
        # Get appropriate template
        intent = intent_result.intent
        templates = self.response_templates.get(intent, self.response_templates[IntentType.UNKNOWN])
        
        # Select response based on context
        response = self._select_contextual_response(context, intent, templates, intent_result)
        
        return response
    
    def _select_contextual_response(self, context: ContextManager, intent: IntentType, 
                                   templates: List[str], result: IntentResult) -> str:
        """Select a response template and personalize it with context"""
        import random
        
        # Select random template
        base_response = random.choice(templates)
        
        # Personalize with user info if available
        user_name = context.user_profile.get("name")
        if user_name and len(templates) > 0:
            # For certain intents, add personalization
            if intent in [IntentType.GREETING, IntentType.GRATITUDE]:
                base_response = f"{base_response.rstrip('!')} {user_name}!"
        
        # Add context-specific information
        response = self._add_context_information(context, intent, base_response, result)
        
        return response
    
    def _add_context_information(self, context: ContextManager, intent: IntentType, 
                                response: str, result: IntentResult) -> str:
        """Add relevant context information to the response"""
        
        # Add entity information if extracted
        if result.entities:
            if "order_id" in result.entities:
                response += f"\n(I found order ID: {result.entities['order_id']})"
            if "email" in result.entities:
                response += f"\n(Using email: {result.entities['email']})"
        
        # Reference previous issues if relevant
        if intent == IntentType.REPORT_ISSUE:
            previous_issues = context.user_profile.get("previous_issues", [])
            if previous_issues:
                response += "\nI see you've had similar issues before. Let me help resolve this quickly."
        
        return response
    
    def get_clarifying_questions(self, intent: IntentType, context: ContextManager) -> List[str]:
        """Generate clarifying questions based on intent and context"""
        questions = {
            IntentType.REPORT_ISSUE: [
                "When did this issue start?",
                "Have you tried any troubleshooting steps?",
                "Is this happening on all devices or just one?"
            ],
            IntentType.TRACK_ORDER: [
                "Do you have your order ID handy?",
                "Would you like me to send tracking updates to your email?"
            ],
            IntentType.BILLING_INQUIRY: [
                "Is this about a specific charge?",
                "Which date range are you asking about?"
            ],
            IntentType.REFUND_REQUEST: [
                "What's the reason for the refund?",
                "Are you returning the item?"
            ]
        }
        
        return questions.get(intent, [])
