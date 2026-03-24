"""
CONTEXT MANAGEMENT DESIGN DOCUMENT
Context-Aware Conversational Chatbot

Comprehensive design documentation for the context management system
that enables multi-turn conversational awareness.
"""

# ==============================================================================
# 1. CONTEXT MANAGER ARCHITECTURE
# ==============================================================================

"""
The ContextManager class is responsible for maintaining all information
about an ongoing conversation, including history, user profile, state,
and metadata.

Key Responsibilities:
---------------------
1. Message History Management
   - Store incoming user messages
   - Store outgoing bot responses
   - Track intent and entities for each message
   - Maintain timestamps

2. User Profile Management
   - Store and update user information
   - Track previous issues
   - Remember user preferences
   - Maintain account-level data

3. Conversation State Tracking
   - Track current conversation phase
   - Enable state transitions
   - Provide state information to other modules

4. Issue Tracking
   - Maintain current issue details
   - Link to previous similar issues
   - Track issue resolution status

5. Session Management
   - Generate unique session IDs
   - Track session start time
   - Export session data for logging

Context Manager Interface:
---------------------------

Public Methods:

1. add_message(speaker, content, intent, entities)
   Purpose: Add a message to conversation history
   Parameters:
     - speaker: "user" or "bot"
     - content: Message text
     - intent: Recognized intent (optional)
     - entities: Extracted entities (optional)

2. get_recent_context(num_messages)
   Purpose: Retrieve last N messages
   Returns: List of Message objects
   Default: Last 5 messages

3. get_full_history()
   Purpose: Retrieve entire conversation
   Returns: Complete message history

4. update_user_profile(**kwargs)
   Purpose: Update user information
   Parameters: Dynamic key-value pairs
   Example: update_user_profile(name="John", email="john@email.com")

5. set_conversation_state(state)
   Purpose: Transition to new conversation state
   Parameters: ConversationState enum value

6. set_current_issue(issue_dict)
   Purpose: Set the issue being discussed
   Parameters: Dictionary with issue details

7. get_context_summary()
   Purpose: Generate context snapshot for dialogue handler
   Returns: Dictionary with current state, user info, recent messages

8. detect_repetition(num_recent)
   Purpose: Detect if user is repeating same concern
   Returns: Boolean (True if repetition detected)

9. export_session()
   Purpose: Export complete session for logging/analysis
   Returns: Dictionary with all session data
"""


# ==============================================================================
# 2. MESSAGE STRUCTURE
# ==============================================================================

"""
Each message in the conversation history is structured as:

@dataclass
class Message:
    speaker: str           # "user" or "bot"
    content: str           # The actual message text
    timestamp: datetime    # When the message was sent
    intent: Optional[str]  # Intent category (if recognized)
    entities: Dict[str, Any]  # Extracted entities

Example Message 1 (User message with intent):
{
    "speaker": "user",
    "content": "I want to track my order #ORD123456",
    "timestamp": "2024-03-24T14:30:15Z",
    "intent": "track_order",
    "entities": {
        "order_id": "ORD123456"
    }
}

Example Message 2 (Bot response):
{
    "speaker": "bot",
    "content": "I can help with that. Let me look up order ORD123456.",
    "timestamp": "2024-03-24T14:30:18Z",
    "intent": null,
    "entities": {}
}

Message Storage Strategy:
------------------------
- All messages stored in conversation_history list
- Ordered chronologically (oldest first)
- In-memory storage (no external DB required for demo)
- Can be exported for persistence
"""


# ==============================================================================
# 3. USER PROFILE STRUCTURE
# ==============================================================================

"""
User profile stores persistent information about the customer:

user_profile = {
    "name": str,                    # Customer's name
    "account_id": str,              # Account number
    "email": str,                   # Email address
    "previous_issues": List[Dict],  # History of issues
    "preferred_solutions": List[str] # Solutions they prefer
}

Example User Profile:
{
    "name": "John Smith",
    "account_id": "ACC123456",
    "email": "john.smith@email.com",
    "previous_issues": [
        {
            "date": "2024-03-20",
            "type": "payment_error",
            "resolution": "Cleared cache and retried"
        },
        {
            "date": "2024-03-10",
            "type": "order_delay",
            "resolution": "Issued replacement shipment"
        }
    ],
    "preferred_solutions": [
        "email_support",
        "self_service_portal"
    ]
}

Fields Used During Conversation:

name:
- Used for personalization: "Hi John, how can I help?"
- Extracted from messages: "I'm John" or "My name is John"
- Or provided via API: provide_context_info()

account_id:
- Used for authorization: "Let me check your account"
- Links to CRM/billing systems
- Provided via API or extracted from email

email:
- Used for updates: "I'll send confirmation to john.smith@email.com"
- Quick access for follow-ups
- Extracted from entities if user provides

previous_issues:
- Used for pattern detection: "I see you had a similar issue before"
- Informs preferred solutions
- Helps with troubleshooting ("Let's try what worked last time")

preferred_solutions:
- Used for personalization: "I know you prefer email support"
- Streamlines resolution process
- Respects user preferences
"""


# ==============================================================================
# 4. CONVERSATION STATE MACHINE
# ==============================================================================

"""
Conversation states and transitions:

State Enum (ConversationState):
- GREETING: Initial greeting phase
- ISSUE_IDENTIFICATION: Identifying what the user needs
- INFORMATION_GATHERING: Collecting necessary details
- SOLUTION_PROVIDING: Offering solution or taking action
- RESOLUTION_CONFIRMATION: Confirming issue is resolved
- CLOSING: Ending the conversation

State Transition Rules:

GREETING
├─ intent: REPORT_ISSUE → ISSUE_IDENTIFICATION
├─ intent: TRACK_ORDER → INFORMATION_GATHERING
├─ intent: BILLING_INQUIRY → INFORMATION_GATHERING
├─ intent: PASSWORD_RESET → INFORMATION_GATHERING
└─ intent: REFUND_REQUEST → ISSUE_IDENTIFICATION

ISSUE_IDENTIFICATION
├─ intent: REPORT_ISSUE → INFORMATION_GATHERING
├─ intent: GENERAL_QUESTION → INFORMATION_GATHERING
└─ intent: COMPLAINT → (stay in current state)

INFORMATION_GATHERING
├─ intent: GENERAL_QUESTION → (stay in current state)
├─ intent: REPORT_ISSUE → SOLUTION_PROVIDING
└─ intent: CLARIFICATION → (stay in current state)

SOLUTION_PROVIDING
├─ intent: GENERAL_QUESTION → (stay in current state)
├─ intent: GRATITUDE → RESOLUTION_CONFIRMATION
└─ intent: CLARIFICATION → (stay in current state)

RESOLUTION_CONFIRMATION
├─ intent: GRATITUDE → CLOSING
├─ intent: CLOSING → CLOSING
└─ intent: REPORT_ISSUE → SOLUTION_PROVIDING

CLOSING
└─ Final state (no transitions)

Key Transition Logic:
--------------------
1. Each state defines valid next states
2. Transitions triggered by specific intents
3. Invalid transitions stay in current state
4. Some intents force state changes regardless

Benefits:
- Ensures logical conversation flow
- Prevents jumping between unrelated states
- Enables predictable bot behavior
- Allows state-specific response selection
"""


# ==============================================================================
# 5. CONTEXT INFORMATION FLOW
# ==============================================================================

"""
How context flows through the system:

STEP 1: User Input Received
┌─────────────────────────────────┐
│ "I can't log into my account"   │
└─────────────────────────────────┘
           ↓
STEP 2: Intent Recognition
┌──────────────────────────────────┐
│ IntentRecognizer processes input  │
│ Intent: PASSWORD_RESET           │
│ Confidence: 0.92                 │
│ Entities: {}                     │
└──────────────────────────────────┘
           ↓
STEP 3: ContextManager Stores
┌──────────────────────────────────┐
│ Adds to conversation_history:    │
│ Message {                        │
│   speaker: "user"               │
│   content: "I can't log in..."  │
│   intent: "password_reset"      │
│ }                              │
└──────────────────────────────────┘
           ↓
STEP 4: State Transition
┌──────────────────────────────────┐
│ Current: GREETING                │
│ Intent: PASSWORD_RESET           │
│ New State: INFORMATION_GATHERING  │
└──────────────────────────────────┘
           ↓
STEP 5: DialogueHandler Prepares Response
┌──────────────────────────────────┐
│ Gets context summary:            │
│ - Current state                  │
│ - Recent messages               │
│ - User profile                  │
│ - Current issue                 │
└──────────────────────────────────┘
           ↓
STEP 6: Response Generation
┌──────────────────────────────────┐
│ Select template for PASSWORD_RESET│
│ "I can help reset your password"  │
│ Personalize with user name        │
│ Add entity extraction prompts    │
└──────────────────────────────────┘
           ↓
STEP 7: Store Bot Response
┌──────────────────────────────────┐
│ Add to conversation_history:    │
│ Message {                        │
│   speaker: "bot"                │
│   content: bot response          │
│ }                              │
└──────────────────────────────────┘
           ↓
STEP 8: Response Sent to User
┌──────────────────────────────────┐
│ "I can help reset your password" │
│ "What email is on your account?" │
└──────────────────────────────────┘

Key Points:
- Every step contributes to context
- Context flows bidirectionally (read and write)
- State maintained throughout conversation
- No context lost during handoffs
"""


# ==============================================================================
# 6. CONTEXT AWARENESS FEATURES
# ==============================================================================

"""
How context enables key chatbot features:

Feature 1: Personalization
----------------------------
Without Context:
  Bot: "Can I help you?"
  
With Context (name):
  Context: user_profile.name = "John"
  Bot: "Hi John! Can I help you?"

With Context (history):
  Context: previous_issues include "payment_error"
  Bot: "Hi John! Is this the same payment issue from last week?"


Feature 2: Smart Follow-Ups
----------------------------
Without Context:
  User: "My order didn't arrive"
  Bot: "Which order?"
  
With Context:
  Context: Recent messages show order_id = "ORD123456"
  Bot: "Looking up ORD123456... I see it shipped on Jan 10"


Feature 3: Repetition Detection
-----------------------------------
Without Context:
  User asks same thing 3 times
  Bot keeps answering the same way
  
With Context:
  Context: detect_repetition() checks last 4 messages
  Bot: "I notice we keep discussing this. Let me escalate to a specialist"


Feature 4: Issue Reference
----------------------------
Without Context:
  User: "This is happening again"
  Bot: "What's happening?"
  
With Context:
  Context: previous_issues + current_issue
  Bot: "I see you had a similar issue last week. Let's try a different approach"


Feature 5: Conversational Continuity
-------------------------------------
Without Context:
  User: "I want to track my order"
  User: "And I have a billing question"
  Bot: "What's your order ID?" [ignores billing question]
  
With Context:
  Context: Tracks both issues, manages topic switching
  Bot: "I'll help with both. Let me get your order first, then we'll address billing"


Feature 6: Information Reuse
----------------------------
Without Context:
  User: "My email is john@email.com"
  User: "Can you confirm the email?"
  Bot: "What's your email?" [forgot it was just provided]
  
With Context:
  Context: recent_messages include email entity
  Bot: "I'll use john@email.com that you provided"
"""


# ==============================================================================
# 7. CONTEXT MEMORY OPTIMIZATION
# ==============================================================================

"""
Context Memory Strategy:

Immediate Access (Last 5 Messages):
- Stored in memory
- Accessed first for relevance
- Fast retrieval
- Prevents information overload

Referenced on Demand (Full History):
- Stored but not immediately used
- Searched when relevant
- Examples: "You mentioned... last time"

Profile Information:
- Loaded once at session start
- Updated as new info discovered
- Persists across multiple conversations

Metadata:
- Session ID, timestamps
- Escalation flags
- User sentiment

Memory Lifecycle:

Session Start:
  → Load user profile
  → Initialize empty conversation history
  → Set initial state to GREETING

During Conversation:
  → Add each message to history
  → Extract and store entities
  → Update user profile as needed
  → Maintain current state

Session End:
  → Mark session as closed
  → Export full session data
  → Store to persistent storage
  → Clear from memory (optional)

Memory Limits:

No Hard Limit in Demo:
  All messages stored in memory list
  Works fine for typical support conversations (20-50 messages)

For Production:
  - Implement message archiving
  - Keep last 50 messages in memory
  - Archive older messages to database
  - Query database for historical context

Size Optimization:
  - Don't store full message objects, use references
  - Compress old messages
  - Aggregate old messages into summaries
  - Store metadata separate from content
"""


# ==============================================================================
# 8. CONTEXT EXPORT AND PERSISTENCE
# ==============================================================================

"""
Session Export Structure:

export_session() returns:
{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "start_time": "2024-03-24T14:30:00Z",
    "duration_seconds": 180.5,
    "conversation_state": "closing",
    "user_profile": {
        "name": "John Smith",
        "account_id": "ACC123456",
        "email": "john.smith@email.com",
        "previous_issues": [...],
        "preferred_solutions": [...]
    },
    "current_issue": {
        "type": "order_tracking",
        "order_id": "ORD123456",
        "status": "shipped"
    },
    "conversation_history": [
        {
            "speaker": "user",
            "content": "Hi, where is my order?",
            "timestamp": "2024-03-24T14:30:05Z",
            "intent": "track_order",
            "entities": {
                "order_id": "ORD123456"
            }
        },
        {
            "speaker": "bot",
            "content": "I can help you track that. Order ORD123456...",
            "timestamp": "2024-03-24T14:30:08Z"
        },
        ...
    ]
}

Use Cases for Export:

1. Session Logging
   - Store all conversations for audit trail
   - Enable conversation history for customer
   - Quality assurance and training

2. Analytics
   - Track metrics: resolution time, user satisfaction
   - Identify common issues
   - Improve response templates

3. Agent Handoff
   - Pass complete context to human agent
   - Enable warm transfer (agent knows full history)
   - No repeated information gathering

4. Conversation Resume
   - Allow customer to resume conversation
   - Session ID identifies previous context
   - Load previous conversation state

5. Machine Learning
   - Train models on real conversations
   - Improve intent recognition
   - Better response generation
"""


# ==============================================================================
# 9. CONTEXT MANAGEMENT BEST PRACTICES
# ==============================================================================

"""
Best Practices:

1. Frequent Updates
   ✓ Update context after every user message
   ✓ Store intent with message
   ✓ Extract and save entities
   ✗ Don't batch context updates

2. Clear Entity Labels
   ✓ use "order_id", "email", "phone"
   ✗ use generic "entity1", "entity2"
   ✓ enables easier retrieval and reference

3. State Transitions
   ✓ Always transition through valid states
   ✓ Log state changes
   ✗ Skip states or jump around
   ✗ return to previous state unexpectedly

4. Profile Privacy
   ✓ Only store necessary information
   ✓ Clear PII after session ends (optional)
   ✗ Store sensitive data unencrypted
   ✗ Share profile across conversations without consent

5. Conversation History
   ✓ Keep chronological order
   ✓ Include timestamps
   ✓ Store speaker and intent
   ✗ Modify historical messages
   ✗ Delete messages from middle of conversation

6. Memory Management
   ✓ Archive old sessions
   ✓ Keep recent context easily accessible
   ✓ Implement retention policies
   ✗ Store unlimited history in memory
   ✗ Load full history for every response

7. Error Handling
   ✓ Handle missing user info gracefully
   ✓ Ask for missing information when needed
   ✗ Crash on missing context
   ✗ Make assumptions about user data

8. Context Validation
   ✓ Confirm extracted entities with user
   ✓ Update profile changes in context
   ✓ Verify account information
   ✗ Assume entities are correct
   ✗ Use outdated profile information
"""


# ==============================================================================
# 10. EXAMPLE: COMPLETE CONTEXT EVOLUTION
# ==============================================================================

"""
The following shows how context evolves through a complete conversation:

============ CONVERSATION START ============
Context State:
  - session_id: "sess-001"
  - conversation_state: GREETING
  - conversation_history: []
  - user_profile: {name: null, account_id: null, ...}

Bot: "Hi there! How can I help?"

============ TURN 1 ============
User: "I need to track my order"

Context Update:
  - Add user message with intent: TRACK_ORDER
  - Transition state: GREETING → INFORMATION_GATHERING
  - conversation_history: [Message(user, "track order", intent=TRACK_ORDER)]

Bot: "I can help! What's your order ID?"

============ TURN 2 ============
User: "It's #ORD123456"

Context Update:
  - Add user message with intent: GENERAL_QUESTION
  - Extract entity: order_id = "ORD123456"
  - Transition state: INFORMATION_GATHERING (same)
  - current_issue: {order_id: "ORD123456", type: "order_tracking"}
  - conversation_history: [..., Message(user, "ORD123456", entities={order_id})]

Bot: "Perfect! Let me check ORD123456. It's on its way and should arrive Friday."

============ TURN 3 ============
User: "Great, thank you!"

Context Update:
  - Add user message with intent: GRATITUDE
  - Transition state: SOLUTION_PROVIDING → RESOLUTION_CONFIRMATION
  - conversation_history: [..., Message(user, "Great, thank you!", intent=GRATITUDE)]

Bot: "You're welcome! Is there anything else I can help with?"

============ TURN 4 ============
User: "Nope, all set!"

Context Update:
  - Add user message with intent: CLOSING
  - Transition state: RESOLUTION_CONFIRMATION → CLOSING
  - conversation_history: [...complete]

Bot: "Thank you for contacting us!"

============ CONVERSATION END ============
Export Session:
  - All context saved
  - 4 turns, 8 total messages
  - Duration: ~3 minutes
  - Issue: Resolved
  - User satisfaction: High (based on gratitude)
"""


if __name__ == "__main__":
    print(__doc__)
