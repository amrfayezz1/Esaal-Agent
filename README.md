# ESAAL AI Chatbot Agent

An AI-powered customer service chatbot for ESAAL Company, featuring intelligent conversation handling, appointment booking, bilingual support (English/Arabic), and seamless human escalation.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI-orange)
![Bilingual](https://img.shields.io/badge/Languages-EN%20%7C%20AR-purple)

## 🌟 Features

### Core Features
- **Knowledge Base Q&A**: Answer customer questions using RAG (Retrieval-Augmented Generation)
- **Appointment Booking**: Multi-turn dialog flow to schedule consultations
- **Booking Management**: Check, view, and cancel existing bookings using a unique reference ID
- **Intent Classification**: Smart routing between KB queries, actions, and escalation
- **Human Escalation**: Detect frustration and seamlessly transfer to human agents
- **Email Notifications**: Automatic booking confirmation emails with booking reference

### Bilingual Support 🌐
- **Full Arabic/English Support**: All responses available in both languages
- **RTL Interface**: Proper right-to-left rendering for Arabic
- **Language Detection**: Automatic language detection OR frontend-controlled
- **Service Translations**: All service types translated dynamically

### Enhanced UX
- **Clickable Options**: Services, dates, times, and confirmations as clickable buttons
- **Text-to-Speech (TTS)**: Toggle voice reading for bot responses
- **Message Timestamps**: HH:MM timestamps on all messages
- **Notification Sounds**: Subtle audio feedback for new messages
- **Quick Reply Buttons**: Pre-defined options for common actions
- **Typing Indicator**: Animated dots while bot is responding

### Analytics & Logging
- **Message Logging**: Track all interactions with intent and sentiment analysis
- **Session Management**: Multi-turn conversation state tracking

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Google Gemini API key ([Get one here](https://aistudio.google.com/))

### Installation

1. **Clone the repository**
   ```bash
   cd ArpuPlusTask
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   # Copy example env file
   cp .env.example .env
   
   # Edit .env and add your credentials
   GOOGLE_API_KEY=your_api_key_here
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASS=your_app_password
   ```

4. **Run the application**
   ```bash
   python api.py
   ```

5. **Open in browser**
   ```
   http://localhost:8000
   ```

## 📁 Project Structure

```
ArpuPlusTask/
├── backend/
│   ├── api.py                 # FastAPI application
│   ├── chat_orchestrator.py   # Main chat logic & dialog management
│   ├── knowledge_base.py      # RAG with ChromaDB
│   ├── rag_chain.py           # Gemini LLM integration (bilingual)
│   ├── intent_classifier.py   # Intent detection
│   ├── entity_extractor.py    # Extract dates, times, services (EN/AR)
│   ├── session_manager.py     # Multi-turn conversation state
│   ├── appointment_manager.py # CSV booking system
│   ├── email_service.py       # SMTP email notifications
│   ├── message_logger.py      # Interaction logging
│   ├── i18n.py                # Internationalization module
│   ├── config.py              # Configuration
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example           # Environment template
│   └── data/
│       ├── chroma_db/         # Vector database
│       └── message_log.csv    # Chat logs
├── frontend/
│   ├── index.html             # Landing page (bilingual)
│   ├── styles.css             # Styling (RTL support)
│   ├── chat.js                # Chat widget logic (TTS, timestamps)
│   ├── i18n.js                # Frontend translations
│   └── flags/                 # Language flag icons
├── Esaal_Knowledge_Base.pdf   # Knowledge base source
├── esaal_appointments_db.csv  # Appointments database
├── DESIGN.md                  # Technical design document
└── README.md                  # This file
```

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Landing page |
| `POST` | `/chat` | Send message to chatbot |

### Chat Request Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "user-123", "message": "What services do you offer?", "language": "en"}'
```

### Response Example

```json
{
  "message": "Esaal offers on-demand consultations with certified experts...",
  "intent": "knowledge_base",
  "sentiment": "neutral",
  "confidence": 0.85,
  "sources": [{"page": 1, "source": "Esaal_Knowledge_Base.pdf"}],
  "quick_options": null
}
```

### Booking Response with Quick Options

```json
{
  "message": "What type of consultation are you looking for?",
  "intent": "action_request",
  "booking_state": "awaiting_service_type",
  "quick_options": [
    {"label": "Mental Health Consultation", "value": "Mental Health Consultation"},
    {"label": "Nutrition Consultation", "value": "Nutrition Consultation"},
    {"label": "Family Counseling", "value": "Family Counseling"}
  ]
}
```

## 💬 Conversation Examples

### Bilingual Knowledge Query
```
User: ما هي الخدمات التي تقدمونها؟
Bot:  نحن نقدم استشارات عند الطلب مع خبراء معتمدين من خلال الرسائل 
      النصية والمكالمات الصوتية ومكالمات الفيديو. تشمل الخدمات 
      الاستشارات الطبية، ودعم الصحة النفسية، والتوجيه الغذائي.

User: When was ESAAL founded?
Bot:  ESAAL was founded in 2018. Is there anything else I can help you with?
```

### Appointment Booking (Arabic)
```
User: أريد حجز موعد
Bot:  يسعدني مساعدتك في حجز موعد!
      ما نوع الاستشارة التي تبحث عنها؟ نحن نقدم:
      [استشارة طبية عامة] [استشارة الصحة النفسية] [استشارة التغذية]

User: [clicks استشارة الصحة النفسية]
Bot:  اختيار رائع! لـاستشارة الصحة النفسية، لدينا مواعيد متاحة في:
      [2025-12-31] [2026-01-01] [2026-01-02]

User: [clicks 2026-01-01]
Bot:  في 2026-01-01، لدينا هذه الأوقات المتاحة:
      [09:00] [14:00] [17:00]

User: [clicks 14:00]
Bot:  ممتاز! لإتمام حجزك، يرجى تقديم:
      • الاسم الكامل
      • البريد الإلكتروني
      • رقم الهاتف

User: أحمد محمد, ahmed@email.com, +20123456789
Bot:  📋 يرجى تأكيد تفاصيل حجزك:
      • الخدمة: استشارة الصحة النفسية
      • التاريخ: 2026-01-01
      • الوقت: 14:00
      • الاسم: أحمد محمد
      [✓ تأكيد] [✗ إلغاء]

User: [clicks ✓ تأكيد]
Bot:  🎉 تم تأكيد موعدك!
      📧 تم إرسال بريد التأكيد إلى ahmed@email.com
      
      🔑 رقم الحجز: ESL-A3F7K2
      احتفظ بهذا الرقم لإدارة موعدك.
```

### Booking Management
```
User: Check booking ESL-A3F7K2
Bot:  📋 Booking Details for ESL-A3F7K2:
      • Service: Mental Health Consultation
      • Date & Time: Thursday, January 1 at 02:00 PM
      • Name: Ahmed Mohamed
      • Status: ✓ Confirmed
      
      [❌ Cancel Booking] [✓ That's all]

User: [clicks ❌ Cancel Booking]
Bot:  ⚠️ Are you sure you want to cancel this booking?
      📅 Mental Health Consultation
      🕐 Thursday, January 1 at 02:00 PM
      
      This action cannot be undone.
      [✓ Yes, Cancel] [✗ Keep it]

User: [clicks ✓ Yes, Cancel]
Bot:  ✓ Booking Cancelled Successfully!
      Your appointment has been cancelled.
      The slot is now available for others.
```

### Human Escalation
```
User: I need to speak to a human please
Bot:  I understand you'd like to speak with a human agent.
      
      I'm connecting you to our support team:
      📧 Email: support@esaal.me
      📞 Phone: +1-800-ESAAL (available 24/7)
      💬 Live Chat: A human agent will join shortly.
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                             │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────────┐   │
│  │ Landing Page│  │  Chat Widget │  │  Translations     │   │
│  │ (RTL Ready) │  │(TTS, Options)│  │  (EN/AR Switch)   │   │
│  └─────────────┘  └──────────────┘  └───────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/JSON (+ language param)
┌───────────────────────────▼─────────────────────────────────┐
│                     FastAPI Backend                         │
│  ┌─────────────────────────────────────────────────────┐    │
│  │            Chat Orchestrator (Brain)                │    │
│  │  ┌──────────────┐  ┌─────────────┐  ┌────────────┐  │    │
│  │  │Intent        │  │Entity       │  │Session     │  │    │
│  │  │Classifier    │  │Extractor    │  │Manager     │  │    │
│  │  │              │  │(EN/AR)      │  │            │  │    │
│  │  └──────────────┘  └─────────────┘  └────────────┘  │    │
│  │                                                     │    │
│  │  ┌──────────────┐  ┌─────────────┐  ┌────────────┐  │    │
│  │  │RAG Chain     │  │Appointment  │  │Email       │  │    │
│  │  │(Gemini+KB)   │  │Manager      │  │Service     │  │    │
│  │  │(Bilingual)   │  │             │  │(SMTP)      │  │    │
│  │  └──────────────┘  └─────────────┘  └────────────┘  │    │
│  │                                                     │    │
│  │  ┌──────────────┐  ┌─────────────┐                  │    │
│  │  │i18n Module   │  │Message      │                  │    │
│  │  │(Translations)│  │Logger       │                  │    │
│  │  └──────────────┘  └─────────────┘                  │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│  ChromaDB    │   │  CSV Files   │   │ Google Gemini│
│  (Vectors)   │   │ (Bookings)   │   │    (LLM)     │
└──────────────┘   └──────────────┘   └──────────────┘
```

## 🔑 Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Backend | FastAPI | REST API framework |
| LLM | Google Gemini 2.0 Flash | Response generation |
| Vector DB | ChromaDB | Knowledge base embeddings |
| Embeddings | sentence-transformers | Local embedding generation |
| Frontend | Vanilla HTML/CSS/JS | Landing page & chat UI |
| i18n | Custom module | Bilingual translations |
| TTS | Web Speech API | Voice reading |
| Email | SMTP (Gmail) | Booking confirmations |
| Data | CSV files | Appointments & logs |

## 🌐 Internationalization (i18n)

The chatbot fully supports English and Arabic:

| Feature | English | Arabic |
|---------|---------|--------|
| UI Direction | LTR | RTL |
| All Messages | ✅ | ✅ |
| Service Names | ✅ | ✅ |
| Quick Options | ✅ | ✅ |
| Confirmation/Cancel | Confirm/Cancel | تأكيد/إلغاء |
| TTS Voice | en-US | ar-SA |

### Language Switching
- Click EN/AR buttons in navigation
- All content updates instantly
- Chat responses match selected language

## 📊 Evaluation Criteria Coverage

| Criteria | Implementation |
|----------|----------------|
| **Accuracy (40%)** | RAG with knowledge base, intent classification, entity extraction, bilingual NLP |
| **Robustness (20%)** | Error handling, graceful fallbacks, escalation detection, Arabic/English support |
| **UX (20%)** | Natural conversation flow, clickable options, TTS, timestamps, quick replies |
| **Code Quality (10%)** | Modular design, documentation, type hints, i18n architecture |
| **Scalability (10%)** | Session management, async API, component separation, extensible translations |

## 🎯 Key Technical Highlights

1. **Bilingual RAG System**: Different system prompts for EN/AR, language-aware responses
2. **Entity Extraction**: Recognizes Arabic service names and date keywords
3. **Quick Options**: Structured data responses rendered as clickable buttons
4. **TTS Integration**: Web Speech API with language-appropriate voices
5. **Email Notifications**: SMTP integration with HTML-formatted confirmations
6. **Session State**: Accumulated entities across multi-turn conversations

## 📝 License

This project was created as a task submission for ESAAL Company.

---
