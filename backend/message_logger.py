"""
Message Logger Module
Logs all chat messages with their detected intent and sentiment to a CSV file.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional
import uuid

from config import MESSAGE_LOG_PATH, IntentType, SentimentType


class MessageLogger:
    """Handles logging of chat messages to CSV file."""
    
    FIELDNAMES = [
        "id",
        "timestamp",
        "session_id",
        "role",  # "user" or "assistant"
        "message",
        "intent",
        "sentiment",
        "confidence_score",
        "escalated",
        "action_taken"
    ]
    
    def __init__(self, log_path: Optional[Path] = None):
        self.log_path = log_path or MESSAGE_LOG_PATH
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """Create the log file with headers if it doesn't exist."""
        if not self.log_path.exists():
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
                writer.writeheader()
    
    def log_message(
        self,
        session_id: str,
        role: str,
        message: str,
        intent: str = IntentType.UNKNOWN,
        sentiment: str = SentimentType.NEUTRAL,
        confidence_score: float = 0.0,
        escalated: bool = False,
        action_taken: Optional[str] = None
    ) -> str:
        """
        Log a message to the CSV file.
        
        Args:
            session_id: Unique identifier for the conversation session
            role: Either "user" or "assistant"
            message: The message content
            intent: Detected intent category
            sentiment: Detected sentiment
            confidence_score: Confidence in the intent/sentiment detection (0-1)
            escalated: Whether the conversation was escalated to human
            action_taken: Description of any action performed
            
        Returns:
            The unique ID of the logged message
        """
        message_id = str(uuid.uuid4())[:8]
        
        row = {
            "id": message_id,
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "role": role,
            "message": message,
            "intent": intent,
            "sentiment": sentiment,
            "confidence_score": round(confidence_score, 3),
            "escalated": escalated,
            "action_taken": action_taken or ""
        }
        
        with open(self.log_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writerow(row)
        
        return message_id
    
    def get_session_history(self, session_id: str) -> list[dict]:
        """Retrieve all messages for a given session."""
        messages = []
        
        with open(self.log_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["session_id"] == session_id:
                    messages.append(row)
        
        return messages
    
    def get_all_logs(self) -> list[dict]:
        """Retrieve all logged messages."""
        with open(self.log_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    
    def get_stats(self) -> dict:
        """Get statistics about logged messages."""
        logs = self.get_all_logs()
        
        if not logs:
            return {"total_messages": 0}
        
        intent_counts = {}
        sentiment_counts = {}
        escalation_count = 0
        
        for log in logs:
            intent = log.get("intent", IntentType.UNKNOWN)
            sentiment = log.get("sentiment", SentimentType.NEUTRAL)
            
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
            
            if log.get("escalated") == "True":
                escalation_count += 1
        
        return {
            "total_messages": len(logs),
            "unique_sessions": len(set(log["session_id"] for log in logs)),
            "intent_distribution": intent_counts,
            "sentiment_distribution": sentiment_counts,
            "escalation_count": escalation_count
        }


# Singleton instance for easy access
_logger_instance = None

def get_logger() -> MessageLogger:
    """Get the singleton MessageLogger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = MessageLogger()
    return _logger_instance


if __name__ == "__main__":
    # Test the message logger
    logger = get_logger()
    
    test_session = "test-session-001"
    
    # Log some test messages
    logger.log_message(
        session_id=test_session,
        role="user",
        message="Hello, I need help with booking an appointment",
        intent=IntentType.ACTION_REQUEST,
        sentiment=SentimentType.NEUTRAL,
        confidence_score=0.92
    )
    
    logger.log_message(
        session_id=test_session,
        role="assistant",
        message="I'd be happy to help you book an appointment. What type of consultation are you looking for?",
        intent=IntentType.ACTION_REQUEST,
        sentiment=SentimentType.POSITIVE,
        confidence_score=0.95,
        action_taken="initiated_appointment_flow"
    )
    
    print("✅ Message Logger Test Complete!")
    print(f"Log file: {logger.log_path}")
    print(f"Stats: {logger.get_stats()}")
