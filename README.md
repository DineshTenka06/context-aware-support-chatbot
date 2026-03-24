<<<<<<< HEAD
# Context-Aware Conversational Chatbot for Customer Support

A comprehensive chatbot system that maintains multi-turn conversational context, recognizes user intents, and handles coherent dialogue for customer support.

## Overview

This chatbot demonstrates professional-grade context management for maintaining natural, context-aware conversations across multiple turns. It's designed for customer support scenarios and includes:

- **Context Memory**: Tracks conversation history, user profile, and conversation state
- **Intent Recognition**: Identifies user intents from natural language input
- **Conversational Flow**: Manages conversation state machine with smooth transitions
- **Dialogue Generation**: Generates contextually appropriate responses

## Architecture

### Core Modules

#### 1. **context_manager.py**
Handles all conversational context:
- `Message`: Dataclass representing a single message
- `ConversationState`: Enum for conversation phases (GREETING, ISSUE_IDENTIFICATION, etc.)
- `ContextManager`: Main class managing:
  - Conversation history
  - User profile
  - Current conversation state
  - Issue tracking
  - Session management

**Key Methods:**
```python
context = ContextManager("session-123")
context.add_message("user", "I have a problem", intent="report_issue")
context.update_user_profile(name="John", email="john@email.com")
context.set_conversation_state(ConversationState.ISSUE_IDENTIFICATION)
summary = context.get_context_summary()
```

#### 2. **intent_recognizer.py**
Recognizes user intent from input:
- `IntentType`: Enum for supported intents (GREETING, REPORT_ISSUE, TRACK_ORDER, etc.)
- `IntentRecognizer`: Recognizes intents using keyword pattern matching
- `IntentResult`: Returns recognized intent with confidence and entities

**Supported Intents:**
- GREETING, CLOSING, GRATITUDE
- REPORT_ISSUE, COMPLAINT
- TRACK_ORDER, REFUND_REQUEST
- BILLING_INQUIRY, PASSWORD_RESET
- GENERAL_QUESTION, UNKNOWN

**Example:**
```python
recognizer = IntentRecognizer()
result = recognizer.recognize_intent("I can't log into my account")
# Result: IntentResult(intent=PASSWORD_RESET, confidence=0.92, entities={})
```

#### 3. **dialogue_handler.py**
Manages conversation flow and response generation:
- Selects appropriate responses based on intent and context
- Manages conversation state transitions
- Personalizes responses with user information
- Generates clarifying questions

**Key Methods:**
```python
handler = DialogueHandler()
response = handler.process_user_input(context, "I have an issue")
questions = handler.get_clarifying_questions(intent, context)
```

#### 4. **chatbot.py**
Main chatbot orchestrator:
- `ConversationalChatbot`: Integrates all components
- Manages session lifecycle
- Provides simple API for conversation

**Usage:**
```python
chatbot = ConversationalChatbot()
chatbot.provide_context_info("John", "ACC123", "john@email.com")
response = chatbot.chat("I need help")
history = chatbot.get_conversation_history()
```

### Supporting Modules

#### 5. **sample_dialogues.py**
Five complete sample conversations demonstrating:
1. Order Tracking
2. Billing Inquiry
3. Technical Support (Password Reset)
4. Complaint Handling
5. Refund Request

Plus a demonstration of context progression during conversation.

**Run samples:**
```bash
python sample_dialogues.py
```

### Documentation

#### 6. **CONVERSATION_FLOW_DESIGN.md**
Comprehensive design documentation including:
- State machine design
- Intent recognition flow
- Context management architecture
- Dialogue generation process
- Multi-turn context awareness
- Edge case handling
- Analytics and metrics

#### 7. **CONTEXT_MANAGEMENT_DESIGN.md**
Detailed context management documentation:
- Context Manager architecture
- Message structure
- User profile structure
- State machine transitions
- Information flow through system
- Context awareness features
- Memory optimization
- Session export/persistence
- Best practices
- Real conversation example with context evolution

## Conversation Flow

### State Machine

```
GREETING
  ↓ (based on intent)
ISSUE_IDENTIFICATION (if issue reported)
  or
INFORMATION_GATHERING (if order/billing/account question)
  ↓
SOLUTION_PROVIDING
  ↓
RESOLUTION_CONFIRMATION
  ↓
CLOSING
```

### Example Conversation

```
Bot: Hi! Welcome to Customer Support. How can I help you today?
User: I can't place an order

Bot: I'm sorry to hear you're experiencing issues. Can you provide more details?
User: It says 'Payment failed' but my card is valid

Bot: Let me help you understand the payment issue...
User: Actually, let me try again... wait, it worked! Thank you for your help!

Bot: You're welcome! Is there anything else I can help with?
User: Nope, all set!

Bot: Thank you for contacting us! Have a great day!
```

## Key Features

### 1. Context Awareness
- Maintains conversation history with timestamps
- Tracks user information and profile
- References previous conversations
- Detects repeated issues/topics

### 2. Intent Recognition
- Pattern-based keyword matching
- Confidence scoring
- Entity extraction (email, phone, order ID, name)
- Multiple intents in one message

### 3. Coherent Dialogue
- State-based response selection
- Personalized responses with user name
- Context-appropriate follow-ups
- Smooth state transitions

### 4. Smart Handling
- Repetition detection - escalates if user repeats issue
- Reference previous context - "I see you had this issue before"
- Extract and remember entities - stores order IDs, emails
- Handle topic switches - gracefully transitions between topics

### 5. Session Management
- Unique session IDs
- Session export with full history
- Duration tracking
- Conversation metadata

## Usage Examples

### Basic Conversation

```python
from chatbot import ConversationalChatbot

# Create chatbot
chatbot = ConversationalChatbot()

# Provide user info (optional)
chatbot.provide_context_info("John Smith", "ACC123456", "john@email.com")

# Start conversation
greeting = chatbot.start_conversation()
print(greeting)

# Chat
response = chatbot.chat("I have a problem with my order")
print(response)

# View history
print(chatbot.get_conversation_history())

# Export session
session_data = chatbot.export_session()
```

### Integration with External Systems

```python
# Load from CRM
user_data = get_user_from_crm("john@email.com")
chatbot.provide_context_info(**user_data)

# Log conversation
chatbot.chat("I need to track my order")
session = chatbot.export_session()
save_to_database(session)

# Resume conversation
previous_session = load_from_database("session-123")
chatbot.context.import_session(previous_session)
response = chatbot.chat("Did that solve the issue?")
```

## Running the Samples

### View Sample Dialogues

```bash
python sample_dialogues.py
```

Output shows 5 complete customer support conversations and context progression example.

### Interactive Chatbot

```python
from chatbot import ConversationalChatbot

chatbot = ConversationalChatbot()
chatbot.provide_context_info("Your Name", "ACC123", "email@example.com")

print(chatbot.start_conversation())

while chatbot.is_active:
    user_input = input("You: ")
    response = chatbot.chat(user_input)
    print(f"Bot: {response}")
```

## Data Structures

### User Profile
```python
{
    "name": "John Smith",
    "account_id": "ACC123456",
    "email": "john@email.com",
    "previous_issues": [
        {"date": "2024-03-20", "type": "payment_error", "resolution": "..."},
        {"date": "2024-03-10", "type": "order_delay", "resolution": "..."}
    ],
    "preferred_solutions": ["email_support", "self_service_portal"]
}
```

### Message in History
```python
{
    "speaker": "user",
    "content": "I can't log in",
    "timestamp": "2024-03-24T14:30:15Z",
    "intent": "password_reset",
    "entities": {}
}
```

### Context Summary
```python
{
    "state": "issue_identification",
    "user_name": "John",
    "account_id": "ACC123456",
    "current_issue": {"type": "password_reset"},
    "recent_messages": ["User: I can't log in", "Bot: Let me help..."],
    "conversation_duration": 45.2,
    "message_count": 4,
    "previous_issues_count": 2
}
```

## Conversation States

| State | Purpose | Typical Flow |
|-------|---------|--------------|
| GREETING | Initial greeting | Bot introduces itself |
| ISSUE_IDENTIFICATION | Determine problem | Bot asks clarifying questions |
| INFORMATION_GATHERING | Collect details | Bot requests necessary info |
| SOLUTION_PROVIDING | Offer resolution | Bot explains solution |
| RESOLUTION_CONFIRMATION | Verify resolution | Bot confirms issue solved |
| CLOSING | End conversation | Bot says goodbye |

## Intent Categories

| Intent | Category | Example |
|--------|----------|---------|
| GREETING | Interaction | "Hello there" |
| REPORT_ISSUE | Support | "I have a problem" |
| TRACK_ORDER | Order | "Where's my order?" |
| BILLING_INQUIRY | Account | "Why was I charged?" |
| PASSWORD_RESET | Account | "I forgot my password" |
| REFUND_REQUEST | Order | "I want a refund" |
| COMPLAINT | Support | "This is terrible!" |
| GRATITUDE | Interaction | "Thank you!" |
| CLOSING | Interaction | "Goodbye" |

## Entity Types Extracted

- **email**: Email addresses (example@domain.com)
- **phone**: Phone numbers (555-555-5555)
- **order_id**: Order IDs (#ORD123456)
- **name**: Customer names mentioned in text

## Advanced Features

### Repetition Detection
Detects if user repeats the same concern and escalates to specialist.

### Context-Based Personalization
- Uses user name: "Hi John!"
- References history: "I see you had this before"
- Smart suggestions: "I recommend..."

### State Transitions
Smooth transitions between conversation phases based on intent.

### Entity Extraction
Automatically extracts and stores relevant information (emails, order IDs, etc.)

## Error Handling

The chatbot gracefully handles:
- Unknown intents → defaults to clarifying questions
- Missing user info → asks for it when needed
- Repeated concerns → escalates to human agent
- Multiple intents in one message → addresses primary first

## Performance Characteristics

- **Response time**: < 100ms (negligible)
- **Memory usage**: Minimal (stores full history in memory)
- **Scalability**: Demo version for single session; production would need:
  - Database backend for persistence
  - Connection pooling for multiple concurrent sessions
  - Message archiving for large conversations
  - Caching layer for frequent queries

## Future Enhancements

1. **Machine Learning Integration**
   - Train intent classifier on real conversations
   - Improve confidence scoring
   - A/B test response templates

2. **Natural Language Understanding**
   - Semantic similarity matching
   - Sentiment analysis
   - Named entity recognition (spaCy/NLTK)

3. **Integration Points**
   - CRM system (Salesforce, HubSpot)
   - Ticketing system (Jira, Zendesk)
   - Knowledge base (wikis, FAQs)
   - Payment systems (Stripe, Square)

4. **Advanced Features**
   - Human handoff mechanism
   - Conversation warm transfer
   - Multi-language support
   - Sentiment-aware responses
   - Proactive suggestions

5. **Analytics**
   - Dashboard for conversation metrics
   - Issue frequency analysis
   - Resolution time tracking
   - Customer satisfaction scoring

## File Structure

```
d:\cerevyn\
├── context_manager.py              # Context management
├── intent_recognizer.py            # Intent recognition
├── dialogue_handler.py             # Dialogue management
├── chatbot.py                      # Main chatbot orchestrator
├── sample_dialogues.py             # Sample conversations
├── CONVERSATION_FLOW_DESIGN.md     # Flow documentation
├── CONTEXT_MANAGEMENT_DESIGN.md    # Context documentation
└── README.md                       # This file
```

## Testing

To verify the system works:

```bash
# Run sample dialogues
python sample_dialogues.py

# Expected: 5 sample conversations + context progression example
```

Each dialogue demonstrates:
- Context awareness (remembering details)
- Intent recognition (understanding customer needs)
- Coherent responses (appropriate to conversation state)
- State transitions (logical flow)
- Personalization (using customer name and history)

## Design Principles

1. **Separation of Concerns**: Each module handles one responsibility
2. **Context-First**: All decisions based on accumulated context
3. **State-Driven**: Conversation state guides behavior
4. **User-Centric**: Responses personalized and context-aware
5. **Extensible**: Easy to add intents and states
6. **Testable**: Modular design enables unit testing

## Conclusion

This chatbot demonstrates professional-grade conversational AI with:
- Multi-turn context awareness
- Intelligent intent recognition
- Coherent dialogue management
- User profile management
- Complete state tracking

Perfect for customer support, helpdesk automation, or conversational AI research.
=======
# context-aware-support-chatbot
“Stateful Python customer support chatbot with multi-turn context, intent + entity extraction, documented flow design, demo scenarios, and full tests.”
>>>>>>> 7059988debc8763297217aa482e9a4197c2fdd45
