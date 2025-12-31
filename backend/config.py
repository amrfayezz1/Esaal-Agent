"""
Configuration module for the ESAAL AI Chatbot Agent.
Loads environment variables and provides centralized config access.
Uses Google Gemini (Free Tier) for LLM and embeddings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
PROJECT_ROOT = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)

# Google Gemini Configuration (Free Tier)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/embedding-001")

# File Paths
KNOWLEDGE_BASE_PATH = Path(os.getenv("KNOWLEDGE_BASE_PATH", PROJECT_ROOT / "Esaal_Knowledge_Base.pdf"))
APPOINTMENTS_DB_PATH = Path(os.getenv("APPOINTMENTS_DB_PATH", PROJECT_ROOT / "esaal_appointments_db.csv"))
MESSAGE_LOG_PATH = Path(os.getenv("MESSAGE_LOG_PATH", DATA_DIR / "message_log.csv"))
VECTOR_DB_PATH = Path(os.getenv("VECTOR_DB_PATH", DATA_DIR / "chroma_db"))

# Intent Classification Categories
class IntentType:
    KNOWLEDGE_BASE = "knowledge_base"
    ACTION_REQUEST = "action_request"  # New booking
    MANAGE_BOOKING = "manage_booking"  # Check/cancel/modify existing booking
    HUMAN_ESCALATION = "human_escalation"
    GREETING = "greeting"
    UNKNOWN = "unknown"

# Sentiment Categories
class SentimentType:
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    FRUSTRATED = "frustrated"


# Context Management Configuration
# Centralized settings for conversation history across all components
class ContextConfig:
    # Number of recent messages to include in context
    HISTORY_MESSAGES = 6
    
    # Number of knowledge base chunks to retrieve for RAG
    RAG_CONTEXT_CHUNKS = 3


# Action Types
class ActionType:
    SCHEDULE_APPOINTMENT = "schedule_appointment"
    CHECK_APPOINTMENT = "check_appointment"
    CANCEL_APPOINTMENT = "cancel_appointment"
    UPDATE_INFO = "update_info"

# Validation
def validate_config():
    """Validate that required configuration is present."""
    errors = []
    
    if not GOOGLE_API_KEY:
        errors.append("GOOGLE_API_KEY is not set. Please set it in your .env file.")
    
    if not KNOWLEDGE_BASE_PATH.exists():
        errors.append(f"Knowledge base PDF not found at: {KNOWLEDGE_BASE_PATH}")
    
    if not APPOINTMENTS_DB_PATH.exists():
        errors.append(f"Appointments database not found at: {APPOINTMENTS_DB_PATH}")
    
    return errors

if __name__ == "__main__":
    # Quick config validation test
    print("=== ESAAL Chatbot Configuration (Gemini) ===")
    print(f"Gemini Model: {GEMINI_MODEL}")
    print(f"Embedding Model: {EMBEDDING_MODEL}")
    print(f"Knowledge Base: {KNOWLEDGE_BASE_PATH}")
    print(f"Appointments DB: {APPOINTMENTS_DB_PATH}")
    print(f"Message Log: {MESSAGE_LOG_PATH}")
    print(f"Vector DB: {VECTOR_DB_PATH}")
    
    errors = validate_config()
    if errors:
        print("\n⚠️  Configuration Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\n✅ Configuration is valid!")
