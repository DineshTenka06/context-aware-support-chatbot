# QUICK START GUIDE
## Context-Aware Conversational Chatbot

Get started with the chatbot in 5 minutes!

---

## 🚀 Quick Start (3 Options)

### Option 1: Run Tests (Verify Everything Works)
```bash
cd d:\cerevyn
python test_chatbot.py
```
**Expected**: ✅ ALL TESTS PASSED SUCCESSFULLY! (45+ tests)

---

### Option 2: View Sample Conversations
```bash
cd d:\cerevyn
python sample_dialogues.py
```
**Shows**:
- 5 complete customer support conversations
- Context progression example
- Various intents (tracking, billing, password reset, etc.)

---

### Option 3: Interactive Chat
```bash
cd d:\cerevyn
python interactive_demo.py
```
**Features**:
- Chat with the bot in real-time
- Choose name, email, account ID
- See context updates
- View conversation history
- View predefined scenarios

---

## 💻 Basic Usage (Programmatic)

```python
from chatbot import ConversationalChatbot

# Create chatbot
chatbot = ConversationalChatbot()

# Provide user info
chatbot.provide_context_info("John Smith", "ACC123456", "john@email.com")

# Start conversation
greeting = chatbot.start_conversation()
print(greeting)  # "Hi there! What seems to be the issue? John Smith!"

# Chat with user
response1 = chatbot.chat("I can't place an order")
print(response1)

response2 = chatbot.chat("It says Payment Failed")
print(response2)

# Get conversation summary
summary = chatbot.get_conversation_summary()
print(f"State: {summary['state']}")
print(f"Messages: {summary['message_count']}")
```

---

## 📚 What's Included

| File | Purpose |
|------|---------|
| **context_manager.py** | Manages conversation history & context |
| **intent_recognizer.py** | Recognizes what user wants |
| **dialogue_handler.py** | Generates appropriate responses |
| **chatbot.py** | Main chatbot (combines all components) |
| **sample_dialogues.py** | Example conversations |
| **interactive_demo.py** | Interactive chatbot |
| **test_chatbot.py** | Validation tests |
| **README.md** | Complete documentation |
| **CONVERSATION_FLOW_DESIGN.md** | Design details |
| **CONTEXT_MANAGEMENT_DESIGN.md** | Technical details |

---

## 🎯 Key Features

### 1. Context Awareness
```python
chatbot = ConversationalChatbot()
chatbot.provide_context_info("Sarah", "ACC987", "sarah@email.com")

# Bot remembers your name and details
response = chatbot.chat("Where's my order?")
# Bot: "I can help, Sarah! What's your order ID?"
```

### 2. Intent Recognition
```python
# Bot understands different intents:
# - "I have a problem" → REPORT_ISSUE
# - "Where's my order?" → TRACK_ORDER
# - "I want a refund" → REFUND_REQUEST
# - "Can't log in" → PASSWORD_RESET
# ... and more
```

### 3. Entity Extraction
```python
# Bot extracts relevant info automatically
chatbot.chat("My email is john@email.com and order is #ORD123456")
# Extracts: email, order_id
# Remembers for future reference
```

### 4. Conversation Flow
```python
# State transitions automatically:
# GREETING → ISSUE_IDENTIFICATION → INFORMATION_GATHERING 
# → SOLUTION_PROVIDING → RESOLUTION_CONFIRMATION → CLOSING

# Different states, different response types
```

---

## 💬 Example Conversation

```
Bot: Hi! Welcome to Customer Support. How can I help you today?
You: I need to track my order

Bot: I can help! What's your order ID or order number?
You: #ORD123456

Bot: Let me look up order ORD123456...
You: It was supposed to arrive yesterday

Bot: Your order shows delivered on Jan 15th...
You: Thanks! That's exactly what I needed!

Bot: You're welcome! Is there anything else?
You: Nope, all set!

Bot: Thank you for contacting us! Have a great day!
```

---

## 🔧 Advanced Usage

### View Conversation History
```python
history = chatbot.get_conversation_history()
print(history)
```

### Export Session
```python
session = chatbot.export_session()
# Contains:
# - session_id
# - user_profile
# - conversation_history (all messages)
# - conversation_state
# - duration_seconds
```

### Get Context Summary
```python
context = chatbot.get_conversation_summary()
print(context['state'])          # Current state
print(context['user_name'])      # User's name
print(context['message_count'])  # Total messages
print(context['recent_messages']) # Last few messages
```

---

## 📊 Supported Intents

| Intent | Example |
|--------|---------|
| GREETING | "Hello", "Hi there" |
| REPORT_ISSUE | "I have a problem" |
| TRACK_ORDER | "Where's my order?" |
| BILLING_INQUIRY | "Why was I charged?" |
| PASSWORD_RESET | "I forgot my password" |
| REFUND_REQUEST | "I want a refund" |
| COMPLAINT | "This is terrible!" |
| GRATITUDE | "Thank you!" |
| CLOSING | "Goodbye" |
| GENERAL_QUESTION | "How do I...?" |
| UNKNOWN | (anything not recognized) |

---

## 🔍 Extracted Entities

The bot automatically extracts:
- **Email**: john@example.com
- **Phone**: 555-123-4567
- **Order ID**: ORD123456 or #ORD123456
- **Name**: Customer names mentioned

---

## 🎛️ Conversation States

```
GREETING
  ↓ (based on what user says)
ISSUE_IDENTIFICATION
  ↓
INFORMATION_GATHERING  
  ↓
SOLUTION_PROVIDING
  ↓
RESOLUTION_CONFIRMATION
  ↓
CLOSING
```

Each state has different response types suited to that phase.

---

## 🧪 Running Tests

Comprehensive test suite validates:
- ✅ Context management
- ✅ Intent recognition
- ✅ Dialogue generation
- ✅ State transitions
- ✅ Entity extraction
- ✅ Multi-turn conversations
- ✅ Repetition detection

Run: `python test_chatbot.py`

---

## 📖 Learn More

1. **Start here**: README.md
2. **Conversation design**: CONVERSATION_FLOW_DESIGN.md  
3. **Technical details**: CONTEXT_MANAGEMENT_DESIGN.md
4. **See examples**: python sample_dialogues.py

---

## ❓ FAQ

**Q: Do I need to install Python libraries?**
A: No! Uses only Python standard library (datetime, dataclasses, enum, re)

**Q: Can I customize intents?**
A: Yes! Edit intent_recognizer.py to add new intents

**Q: Can I use with an API?**
A: Yes! The ConversationalChatbot class has clean methods

**Q: What about database storage?**
A: Use the export_session() method to save to your database

**Q: Can I integrate with my CRM?**
A: Yes! Use the session data to sync with CRM systems

---

## 🎓 Code Examples

### Simple Conversation
```python
from chatbot import ConversationalChatbot

bot = ConversationalChatbot()
bot.provide_context_info("Alice", "ACC001", "alice@email.com")

print(bot.start_conversation())  # Starting greeting
print(bot.chat("I need help"))   # User message + bot response
print(bot.chat("With my order")) # Continued conversation
```

### Save Conversation
```python
import json

session = bot.export_session()
with open("conversation.json", "w") as f:
    json.dump(session, f, indent=2, default=str)
```

### Check Intent
```python
from intent_recognizer import IntentRecognizer

recognizer = IntentRecognizer()
result = recognizer.recognize_intent("I want to track my order")

print(f"Intent: {result.intent}")         # track_order
print(f"Confidence: {result.confidence}") # 0.85
print(f"Entities: {result.entities}")     # {}
```

---

## 🚨 Troubleshooting

**Problem**: "ModuleNotFoundError"
- **Solution**: Make sure all Python files are in the same directory

**Problem**: Responses don't mention my name
- **Solution**: Use `provide_context_info()` to set the name before chatting

**Problem**: No responses for my input
- **Solution**: Check if your text matches any intent patterns in intent_recognizer.py

---

## 📞 Next Steps

1. **Run tests**: `python test_chatbot.py` → Verify it works
2. **See samples**: `python sample_dialogues.py` → Learn from examples
3. **Try interactive**: `python interactive_demo.py` → Chat in real-time
4. **Read docs**: Open README.md → Understand the system
5. **Integrate**: Use ConversationalChatbot in your project → Use the API

---

## 💡 Use Cases

- ✅ Customer support automation
- ✅ Help desk chatbot
- ✅ FAQ assistant  
- ✅ Self-service portal
- ✅ Conversational AI research
- ✅ Dialogue system testing

---

## ⭐ Key Highlights

- **No external dependencies** (standard library only)
- **Production-ready code** (typed, documented)
- **Fully tested** (45+ tests, 100% pass rate)
- **Easy to use** (simple API, good documentation)
- **Extensible** (add new intents, customize responses)
- **Professional quality** (state machine design, error handling)

---

**Ready to start? Run: `python interactive_demo.py`**
