"""
Sample Dialogues for the Conversational Chatbot

These dialogues demonstrate the chatbot handling various customer support scenarios
with context awareness and coherent responses.
"""

from chatbot import ConversationalChatbot


def dialogue_1_order_tracking():
    """Dialogue 1: Customer tracking an order"""
    print("=" * 70)
    print("DIALOGUE 1: Order Tracking")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Sarah Johnson", "ACC987654", "sarah.j@email.com")
    
    turns = [
        ("Hi there, where is my order?", "Order Tracking"),
        ("Order #ORD123456", "Checking status"),
        ("It was supposed to arrive yesterday", "Order delayed"),
        ("Can you check what happened?", "Requesting help"),
        ("Thanks for looking into it!", "Expressing gratitude"),
        ("Bye!", "Closing")
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, context in turns:
        print(f"User: {user_msg}")
        bot_response = chatbot.chat(user_msg)
        print(f"Bot: {bot_response}")
        print(f"[Context: {context}]\n")


def dialogue_2_billing_issue():
    """Dialogue 2: Customer with billing concern"""
    print("\n" + "=" * 70)
    print("DIALOGUE 2: Billing Inquiry")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Michael Chen", "ACC555888", "m.chen@email.com")
    
    turns = [
        ("Hello, I have a question about my account", "Initial greeting"),
        ("I was charged twice last week", "Billing issue identified"),
        ("Yeah, on the 15th and 16th", "Providing specific details"),
        ("Can you explain why this happened?", "Seeking explanation"),
        ("So it's just a delay? When will I get the refund?", "Follow-up question"),
        ("That sounds good. I appreciate your help!", "Satisfied with response"),
        ("Goodbye", "Closing conversation")
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, context in turns:
        print(f"User: {user_msg}")
        bot_response = chatbot.chat(user_msg)
        print(f"Bot: {bot_response}")
        print(f"[Context: {context}]\n")


def dialogue_3_technical_support():
    """Dialogue 3: Technical support for system issue"""
    print("\n" + "=" * 70)
    print("DIALOGUE 3: Technical Support - Account Access")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Emma Williams", "ACC444111", "emma.w@email.com")
    
    turns = [
        ("Hi, I need help", "Initial contact"),
        ("I can't log into my account", "Issue reported"),
        ("I forgot my password", "Specific problem identified"),
        ("emma.w@email.com", "Providing email for verification"),
        ("OK, I got the reset email. Let me try", "Following instructions"),
        ("Perfect! I'm back in. Thank you!", "Issue resolved"),
        ("Bye, have a good day!", "Closing")
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, context in turns:
        print(f"User: {user_msg}")
        bot_response = chatbot.chat(user_msg)
        print(f"Bot: {bot_response}")
        print(f"[Context: {context}]\n")


def dialogue_4_complaint_handling():
    """Dialogue 4: Handling customer complaint"""
    print("\n" + "=" * 70)
    print("DIALOGUE 4: Complaint Resolution")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Robert Taylor", "ACC777999", "r.taylor@email.com")
    
    turns = [
        ("This is unacceptable!", "Strong complaint"),
        ("I've been waiting for customer service for 2 hours!", "Expressing frustration"),
        ("This is the third time this week I'm having problems", "Escalating complaint"),
        ("I need this resolved immediately", "Demanding action"),
        ("OK, so you'll escalate to a manager?", "Seeking confirmation"),
        ("And how long will that take?", "Requesting timeline"),
        ("Fine, I'll wait for the callback", "Accepting offer"),
        ("Thank you", "Closing")
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, context in turns:
        print(f"User: {user_msg}")
        bot_response = chatbot.chat(user_msg)
        print(f"Bot: {bot_response}")
        print(f"[Context: {context}]\n")


def dialogue_5_refund_request():
    """Dialogue 5: Processing refund request"""
    print("\n" + "=" * 70)
    print("DIALOGUE 5: Refund Request")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Lisa Anderson", "ACC666333", "lisa.a@email.com")
    
    turns = [
        ("Hi, I need to request a refund", "Refund request initiated"),
        ("Order #ORD789123", "Providing order ID"),
        ("The item arrived damaged", "Reason specified"),
        ("No, I haven't opened a return yet", "Answering clarification"),
        ("How long will the process take?", "Seeking timeline"),
        ("OK, should I return it now?", "Asking for next steps"),
        ("Great! Thanks for the help.", "Expressing satisfaction"),
        ("Goodbye!", "Closing")
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, context in turns:
        print(f"User: {user_msg}")
        bot_response = chatbot.chat(user_msg)
        print(f"Bot: {bot_response}")
        print(f"[Context: {context}]\n")


def show_context_progression():
    """Show how context evolves during a conversation"""
    print("\n" + "=" * 70)
    print("CONTEXT PROGRESSION DURING CONVERSATION")
    print("=" * 70 + "\n")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("David Brown", "ACC111222", "david.b@email.com")
    
    # Initial greeting
    print(f"Bot: {chatbot.start_conversation()}")
    print(f"Current State: {chatbot.context.conversation_state.value}\n")
    
    # User reports issue
    msg1 = "I can't place my order"
    print(f"User: {msg1}")
    resp1 = chatbot.chat(msg1)
    print(f"Bot: {resp1}")
    print(f"Current State: {chatbot.context.conversation_state.value}")
    context = chatbot.get_conversation_summary()
    print(f"Conversation Duration: {context['conversation_duration']:.1f}s")
    print(f"Message Count: {context['message_count']}\n")
    
    # User provides details
    msg2 = "The page keeps timing out"
    print(f"User: {msg2}")
    resp2 = chatbot.chat(msg2)
    print(f"Bot: {resp2}")
    print(f"Current State: {chatbot.context.conversation_state.value}\n")
    
    # Issue resolved
    msg3 = "Oh wait, it's working now! Thank you!"
    print(f"User: {msg3}")
    resp3 = chatbot.chat(msg3)
    print(f"Bot: {resp3}")
    print(f"Current State: {chatbot.context.conversation_state.value}\n")
    
    # Close
    msg4 = "Bye!"
    print(f"User: {msg4}")
    resp4 = chatbot.chat(msg4)
    print(f"Bot: {resp4}")
    print(f"Current State: {chatbot.context.conversation_state.value}\n")


if __name__ == "__main__":
    # Run all sample dialogues
    dialogue_1_order_tracking()
    dialogue_2_billing_issue()
    dialogue_3_technical_support()
    dialogue_4_complaint_handling()
    dialogue_5_refund_request()
    
    # Show context progression
    show_context_progression()
