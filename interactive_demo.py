"""
Interactive Chatbot Demo

This script provides an interactive demo of the chatbot system.
Run this to chat with the bot in real-time.
"""

from chatbot import ConversationalChatbot
import json


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def print_context_info(chatbot):
    """Print current context information"""
    context = chatbot.get_conversation_summary()
    print("\n📊 CONTEXT INFO:")
    print(f"  State: {context['state']}")
    print(f"  Messages: {context['message_count']}")
    print(f"  Duration: {context['conversation_duration']:.1f}s")
    if context['user_name']:
        print(f"  User: {context['user_name']}")


def run_interactive_demo():
    """Run interactive chatbot demo"""
    print_header("INTERACTIVE CUSTOMER SUPPORT CHATBOT")
    
    print("Welcome to the Interactive Chatbot Demo!")
    print("This demonstrates a context-aware conversational AI for customer support.\n")
    
    # Get user information
    print("First, let's set up your profile:")
    name = input("  Your name: ").strip() or "Customer"
    email = input("  Your email: ").strip() or "customer@email.com"
    account = input("  Your account ID (or press enter to skip): ").strip() or "ACC000000"
    
    # Initialize chatbot
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info(name, account, email)
    
    print_header(f"CHAT SESSION WITH {name.upper()}")
    
    # Start conversation
    greeting = chatbot.start_conversation()
    print(f"🤖 Bot: {greeting}\n")
    
    conversation_count = 1
    
    # Main chat loop
    while chatbot.is_active:
        try:
            user_input = input("👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Generate response
            response = chatbot.chat(user_input)
            print(f"🤖 Bot: {response}")
            
            # Show context after every few messages
            if conversation_count % 3 == 0:
                print_context_info(chatbot)
            
            conversation_count += 1
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Demo interrupted by user")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            continue
    
    # Show final summary
    if not chatbot.is_active:
        print_header("SESSION ENDED")
    else:
        print_header("CONVERSATION SUMMARY")
    
    # Export and display session data
    session = chatbot.export_session()
    summary = chatbot.get_conversation_summary()
    
    print(f"Session ID: {session['session_id']}")
    print(f"Duration: {session['duration_seconds']:.1f} seconds")
    print(f"Total Messages: {len(session['conversation_history'])}")
    print(f"Final State: {session['conversation_state']}")
    
    if session['user_profile']['name']:
        print(f"User: {session['user_profile']['name']}")
        print(f"Email: {session['user_profile']['email']}")
    
    print("\n📝 CONVERSATION HISTORY:")
    print("-" * 70)
    
    for i, msg in enumerate(session['conversation_history'], 1):
        speaker = "👤 USER" if msg['speaker'] == 'user' else "🤖 BOT"
        print(f"\n{i}. {speaker}")
        print(f"   {msg['content']}")
        if msg.get('intent'):
            print(f"   [Intent: {msg['intent']}]")
    
    print("\n" + "-" * 70)


def run_predefined_scenario():
    """Run a predefined scenario"""
    print_header("PREDEFINED SCENARIO: ORDER TRACKING")
    
    chatbot = ConversationalChatbot()
    chatbot.provide_context_info("Sarah Johnson", "ACC987654", "sarah.j@email.com")
    
    scenario = [
        ("Where is my order?", "Order Tracking Request"),
        ("It's order #ORD123456", "Providing Order ID"),
        ("It was supposed to arrive yesterday", "Reporting Delay"),
    ]
    
    print(f"Bot: {chatbot.start_conversation()}\n")
    
    for user_msg, description in scenario:
        print(f"👤 User: {user_msg}")
        print(f"   [{description}]")
        
        response = chatbot.chat(user_msg)
        print(f"🤖 Bot: {response}\n")
        
        # Show state info
        context = chatbot.get_conversation_summary()
        print(f"   [State: {context['state']}]\n")
    
    # Show final state
    print_header("SCENARIO COMPLETE")
    session = chatbot.export_session()
    print(f"Messages exchanged: {len(session['conversation_history'])}")
    print(f"Session duration: {session['duration_seconds']:.1f}s")
    print(f"Final state: {session['conversation_state']}")


def show_features_overview():
    """Show overview of chatbot features"""
    print_header("CHATBOT FEATURES OVERVIEW")
    
    print("""
1. CONTEXT AWARENESS
   ✓ Maintains conversation history
   ✓ Tracks user profile information
   ✓ References previous interactions
   ✓ Detects repetition and escalates
   
2. INTENT RECOGNITION
   ✓ Identifies user intent from text
   ✓ Extracts relevant entities (email, order ID, etc.)
   ✓ Provides confidence scoring
   ✓ Handles multiple intents

3. COHERENT DIALOGUE
   ✓ State-based response selection
   ✓ Smooth state transitions
   ✓ Personalized responses
   ✓ Context-appropriate follow-ups

4. STATE MANAGEMENT
   ✓ GREETING: Initial contact
   ✓ ISSUE_IDENTIFICATION: Problem diagnosis
   ✓ INFORMATION_GATHERING: Detail collection
   ✓ SOLUTION_PROVIDING: Offering help
   ✓ RESOLUTION_CONFIRMATION: Verification
   ✓ CLOSING: End conversation

5. SUPPORTED INTENTS
   ✓ GREETING, CLOSING, GRATITUDE
   ✓ REPORT_ISSUE, COMPLAINT
   ✓ TRACK_ORDER, REFUND_REQUEST
   ✓ BILLING_INQUIRY, PASSWORD_RESET
   ✓ GENERAL_QUESTION, UNKNOWN

6. ENTITY EXTRACTION
   ✓ Email addresses
   ✓ Phone numbers
   ✓ Order IDs
   ✓ Customer names
   
7. SESSION MANAGEMENT
   ✓ Unique session IDs
   ✓ Full history export
   ✓ Duration tracking
   ✓ Metadata storage
    """)


def show_menu():
    """Display main menu"""
    print_header("MAIN MENU")
    print("""
1. Interactive Chat
   Start a real-time conversation with the chatbot
   
2. Run Predefined Scenario
   See a pre-scripted example conversation
   
3. View Features Overview
   Learn about chatbot capabilities
   
4. Exit
   Close the demo
    """)


def main():
    """Main entry point"""
    print("\n" * 2)
    
    while True:
        show_menu()
        
        choice = input("Select an option (1-4): ").strip()
        
        if choice == "1":
            run_interactive_demo()
        elif choice == "2":
            run_predefined_scenario()
        elif choice == "3":
            show_features_overview()
        elif choice == "4":
            print("\n👋 Thanks for trying the chatbot demo! Goodbye!\n")
            break
        else:
            print("❌ Invalid option. Please try again.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo terminated. Goodbye!\n")
