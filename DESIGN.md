# ESAAL AI Chatbot - Design Document

## Executive Summary

This document describes the architecture and design decisions for the ESAAL AI Chatbot Agent, an intelligent customer service system that handles knowledge-based inquiries, appointment booking, human escalation, and provides full bilingual support (English/Arabic).

---

## 1. System Overview

### 1.1 Objective

Build an AI-powered chatbot that:
1. Answers customer questions using a knowledge base (RAG)
2. Guides users through appointment booking with clickable options
3. Intelligently routes to human agents when needed
4. Supports both English and Arabic languages
5. Provides voice reading (TTS) for accessibility
6. Sends email confirmations for bookings
7. Logs all interactions for analytics

### 1.2 High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         User                                 │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                    Web Frontend                              │
│    • Landing Page (HTML/CSS, RTL support)                    │
│    • Chat Widget (JavaScript, TTS enabled)                   │
│    • i18n System (EN/AR switching)                           │
│    • Quick Options (clickable buttons)                       │
└───────────────────────────┬──────────────────────────────────┘
                            │ REST API (JSON + language param)
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              Chat Orchestrator                         │  │
│  │  • Routes requests based on intent                     │  │
│  │  • Manages conversation state                          │  │
│  │  • Coordinates all components                          │  │
│  │  • Applies language-specific responses                 │  │
│  └────────────────────────────────────────────────────────┘  │
│           │              │              │                    │
│     ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐              │
│     │ RAG Chain │  │Appointment│  │ Escalation│              │
│     │ (KB Q&A)  │  │  Manager  │  │  Handler  │              │
│     │(Bilingual)│  │           │  │           │              │
│     └───────────┘  └───────────┘  └───────────┘              │
│           │              │              │                    │
│     ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐              │
│     │   i18n    │  │  Email    │  │  Message  │              │
│     │  Module   │  │  Service  │  │  Logger   │              │
│     └───────────┘  └───────────┘  └───────────┘              │
└──────────────────────────────────────────────────────────────┘
            │                  │                │
            ▼                  ▼                ▼
      ┌──────────┐      ┌──────────┐      ┌──────────┐
      │ChromaDB  │      │CSV Files │      │ Gemini   │
      │(Vectors) │      │(Booking) │      │  (LLM)   │
      └──────────┘      └──────────┘      └──────────┘
```

---

## 2. Component Design

### 2.1 Chat Orchestrator (`chat_orchestrator.py`)

**Purpose**: Central coordinator that routes user messages to appropriate handlers.

**Flow**:
```
1. Receive message (session_id, message, language)
2. Get/create session
3. Set language (from frontend or detect from message)
4. Classify intent (greeting, KB, action, escalation)
5. Extract entities if action (EN/AR aware)
6. Route to handler:
   - GREETING → greeting response (localized)
   - KNOWLEDGE_BASE → RAG chain (bilingual prompts)
   - ACTION_REQUEST → appointment flow (with quick_options)
   - HUMAN_ESCALATION → escalation handler
7. Log message and response
8. Return response with quick_options if applicable
```

**Key Design Decisions**:
- Singleton pattern for shared components
- Session-based state management
- Intent-based routing (not hardcoded flows)
- Language passed from frontend for consistent UX
- Quick options returned as structured data

### 2.2 RAG System (`knowledge_base.py` + `rag_chain.py`)

**Purpose**: Answer questions using the knowledge base PDF.

**Architecture**:
```
PDF → Text Chunks → Vector Embeddings → ChromaDB
                                            │
User Query → Embedding → Similarity Search ─┘
                                            │
                              Top 3 Chunks ─┘
                                            │
                    Context + Query → Gemini → Response
                                  ↓
                    (Uses EN or AR system prompt based on language)
```

**Bilingual Support**:
- Separate system prompts for English and Arabic
- Arabic prompt includes: "يجب أن تكون جميع ردودك باللغة العربية"
- Response language matches user's selected language

**Key Design Decisions**:
- **Local Embeddings**: Using `sentence-transformers`
- **Persistent Storage**: ChromaDB stores vectors on disk for fast startup
- **Chunk Size**: 500 characters with 100 character overlap for context continuity
- **Top-K Retrieval**: Returns 3 most relevant chunks for context
- **Bilingual Prompts**: Different system prompts for EN/AR

### 2.3 Intent Classification (`intent_classifier.py`)

**Purpose**: Determine user intent for routing.

**Intent Types**:
| Intent | Examples (EN) | Examples (AR) |
|--------|------------|------------|
| `GREETING` | "Hello", "Hi there" | "مرحبا", "السلام عليكم" |
| `KNOWLEDGE_BASE` | "What services do you offer?" | "ما هي الخدمات؟" |
| `ACTION_REQUEST` | "I want to book an appointment" | "أريد حجز موعد" |
| `HUMAN_ESCALATION` | "Speak to a human" | "أريد التحدث مع شخص" |

**Approach**: LLM-based with conversation history context
- Passes last N messages for context
- Handles implicit intent (e.g., "yes" after service question → booking)
- Bilingual pattern recognition

### 2.4 Entity Extraction (`entity_extractor.py`)

**Purpose**: Extract structured data from user messages for booking.

**Entities Extracted**:
- `service_type`: Type of consultation (EN or AR)
- `date`: Preferred date (normalized to YYYY-MM-DD)
- `time`: Preferred time
- `name`, `email`, `phone`: Contact details

**Bilingual Support**:
```python
KNOWN_SERVICES_AR = {
    'استشارة الصحة النفسية': 'Mental Health Consultation',
    'استشارة التغذية': 'Nutrition Consultation',
    'الاستشارات الأسرية': 'Family Counseling',
    # ...
}

DATE_KEYWORDS_AR = {
    'اليوم': 'today',
    'غدا': 'tomorrow',
    'الأسبوع القادم': 'next week',
}
```

**Approach**: LLM-based extraction with regex fallback
- Gemini for accurate extraction
- Regex patterns for common formats (email, phone)
- Arabic service name normalization to English for DB lookup
- Date normalization ("tomorrow" / "غدا" → "2025-01-05")

### 2.5 Internationalization (`i18n.py`)

**Purpose**: Centralized translation management for all static responses.

**Structure**:
```python
TRANSLATIONS = {
    'greeting': {
        'en': "Hello! Welcome to ESAAL. How can I assist you today?",
        'ar': "مرحباً بك في إسأل! كيف يمكنني مساعدتك اليوم؟"
    },
    'ask_service': {
        'en': "What type of consultation are you looking for?\n{services_list}",
        'ar': "ما نوع الاستشارة التي تبحث عنها؟\n{services_list}"
    },
    # ... 30+ translation keys
}

SERVICE_TRANSLATIONS = {
    'Mental Health Consultation': 'استشارة الصحة النفسية',
    'Nutrition Consultation': 'استشارة التغذية',
    # ...
}
```

**Functions**:
- `get_text(key, lang, **params)`: Get translated string with formatting
- `detect_language(text)`: Detect if text is Arabic or English
- `translate_service(service, lang)`: Translate service names
- `translate_services_list(services, lang)`: Translate service lists

### 2.6 Session Management (`session_manager.py`)

**Purpose**: Track conversation state across multiple turns.

**Session State**:
```python
class Session:
    session_id: str
    messages: List[Message]        # Conversation history
    current_action: str            # e.g., "booking_appointment"
    action_step: int               # Current step in flow
    collected_entities: dict       # Accumulated booking info
    failed_attempts: int           # For escalation detection
    language: str                  # 'en' or 'ar'
```

**Key Design Decisions**:
- In-memory storage (fast, suitable for demo)
- 1-hour expiration for inactive sessions
- Entity accumulation across turns
- Language persisted in session

### 2.7 Appointment Manager (`appointment_manager.py`)

**Purpose**: Manage appointment slots in CSV database.

**Operations**:
- `get_available_slots()`: List unbooked slots
- `find_matching_slot()`: Find slot by criteria
- `book_slot()`: Mark slot as BOOKED

**CSV Structure**:
```csv
date_time,specialization,booking,customer_name,customer_email,customer_phone
2025-01-05 10:00,General Medical Consultation,,,,
2025-01-05 14:00,Mental Health Consultation,BOOKED,Ahmed,ahmed@email.com,+20123456789
```

### 2.8 Email Service (`email_service.py`)

**Purpose**: Send booking confirmation emails.

**Features**:
- SMTP integration (Gmail)
- HTML-formatted emails
- Includes appointment details
- Async-compatible

---

## 3. API Design

### 3.1 Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serve landing page |
| `/chat` | POST | Main chat endpoint |

### 3.2 Chat Request/Response

**Request**:
```json
{
  "session_id": "user-123",
  "message": "أريد حجز موعد",
  "language": "ar"
}
```

**Response**:
```json
{
  "message": "يسعدني مساعدتك في حجز موعد!\n\nما نوع الاستشارة...",
  "intent": "action_request",
  "sentiment": "neutral",
  "confidence": 0.95,
  "action_taken": "asking_for_service_type",
  "booking_state": "awaiting_service_type",
  "quick_options": [
    {"label": "استشارة الصحة النفسية", "value": "استشارة الصحة النفسية"},
    {"label": "استشارة التغذية", "value": "استشارة التغذية"},
    {"label": "الاستشارات الأسرية", "value": "الاستشارات الأسرية"}
  ],
  "escalated": false
}
```

---

## 4. Frontend Design

### 4.1 Landing Page

**Design Inspiration**: esaal.me website
- **Primary Color**: Teal (#004d4d)
- **Style**: Modern, clean, professional
- **Sections**: Hero, Services, How It Works, Testimonials, Footer
- **RTL Support**: Full right-to-left rendering for Arabic

### 4.2 Chat Widget

**Components**:
1. **FAB (Floating Action Button)**: Always visible in bottom-right
2. **Popup Message**: Appears after 3 seconds to encourage interaction
3. **Chat Window**: Expandable with message bubbles
4. **Header Actions**: TTS toggle, restart, minimize buttons
5. **Input Field**: Multi-line text input with send button
6. **Quick Options**: Clickable buttons below bot messages

**UX Features**:
- Typing indicator (animated dots) while waiting
- Auto-scroll to latest message
- Message timestamps (HH:MM)
- Notification sounds on new messages
- TTS toggle for voice reading
- Quick option buttons for dates/times/services/confirmation
- Buttons removed after selection

### 4.3 i18n System (`i18n.js`)

**Features**:
- Language switcher (EN/AR buttons)
- RTL direction switching
- All UI text translated
- Persistent language preference
- Exposes `window.i18n.getCurrentLanguage()`

---

## 5. Data Flow Examples

### 5.1 Bilingual Knowledge Base Query

```
User: "ما هي الخدمات؟" (language: ar)

1. Orchestrator receives message
2. Language set to 'ar' from frontend
3. Intent Classifier → KNOWLEDGE_BASE
4. RAG Chain:
   a. Search ChromaDB for "services"
   b. Retrieve top 3 relevant chunks
   c. Send to Gemini with ARABIC system prompt
   d. Generate Arabic response
5. Log message and response
6. Return to user

Bot: "نحن نقدم استشارات عند الطلب مع خبراء معتمدين..."
```

### 5.2 Appointment Booking with Quick Options

```
User: "Book appointment" (language: en)

Turn 1:
  Intent: ACTION_REQUEST
  Entities: {}
  Missing: service_type, date, time
  Response: "What type of consultation?"
  quick_options: [
    {label: "Mental Health", value: "Mental Health Consultation"},
    {label: "Nutrition", value: "Nutrition Consultation"},
    ...
  ]

User: [clicks "Mental Health"] → sends "Mental Health Consultation"

Turn 2:
  Intent: (in booking flow)
  Entities: {service_type: "Mental Health Consultation"}
  Missing: date, time
  Response: "Available dates:"
  quick_options: [
    {label: "2025-12-31", value: "2025-12-31"},
    {label: "2026-01-01", value: "2026-01-01"},
    ...
  ]

User: [clicks "2026-01-01"]

Turn 3:
  Entities: {service_type: "...", date: "2026-01-01"}
  Response: "Available times:"
  quick_options: [
    {label: "09:00", value: "09:00"},
    {label: "14:00", value: "14:00"},
  ]

... continues until confirmation
```

---

## 6. Error Handling

### 6.1 API Errors
- Rate limit → Retry with exponential backoff
- Network error → User-friendly message (localized)

### 6.2 Missing Information
- Knowledge not in KB → "I don't have that information" (localized)
- No available slots → Suggest alternatives

### 6.3 User Frustration
- Detected via patterns ("!!!", "useless", repeated failures)
- Triggers human escalation

---

## 7. Security Considerations

- **API Keys**: Stored in `.env`, not committed to git
- **Email Credentials**: App-specific passwords, not primary credentials
- **CORS**: Configured for frontend access
- **Input Validation**: Pydantic models validate all inputs
- **No PII Storage**: Messages logged without identifying info

---

## 8. Scalability Considerations

### Current Implementation (Demo)
- In-memory session storage
- CSV file for appointments
- Single process

### Production Recommendations
- Redis for session storage
- PostgreSQL for appointments
- Multiple worker processes
- Rate limiting per session
- Caching for KB responses
- CDN for static assets

---

## 9. Testing Strategy

### Unit Tests
- Intent classification accuracy
- Entity extraction correctness
- Date normalization
- Translation function coverage

### Integration Tests
- Full conversation flows
- API endpoint responses
- Booking workflow
- Bilingual responses

### E2E Tests
- Frontend chat widget
- Complete user journeys
- Language switching
- TTS functionality

---

## 10. Implemented Features (v1.0)

| Feature | Status | Notes |
|---------|--------|-------|
| RAG Knowledge Base | ✅ | ChromaDB + Gemini |
| Intent Classification | ✅ | LLM with context |
| Entity Extraction | ✅ | LLM + regex, bilingual |
| Appointment Booking | ✅ | Multi-turn with CSV |
| Human Escalation | ✅ | Pattern detection |
| Bilingual (EN/AR) | ✅ | Full i18n support |
| RTL Interface | ✅ | CSS direction switching |
| Quick Options | ✅ | Clickable buttons |
| TTS | ✅ | Web Speech API |
| Timestamps | ✅ | HH:MM on messages |
| Notification Sound | ✅ | Web Audio API |
| Email Confirmations | ✅ | SMTP integration |
| Message Logging | ✅ | CSV with metadata |

---

## Appendix A: Technology Justification

| Choice | Alternatives Considered | Reason |
|--------|------------------------|--------|
| FastAPI | Flask, Django | Async support, automatic OpenAPI docs |
| ChromaDB | Pinecone, Weaviate | Local, no cloud setup, persistent |
| Gemini | OpenAI GPT-4 | Free tier, fast, good quality |
| Vanilla JS | React, Vue | Simpler for demo, no build step |
| Web Speech API | Google Cloud TTS | Free, no API needed, browser-native |
| CSS RTL | Third-party libs | Native browser support, cleaner |

---

*Document Version: 2.0*
*Last Updated: December 2024*
