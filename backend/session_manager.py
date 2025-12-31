"""
Session Management Module
==========================
Tracks conversation state across multiple turns.

WHY SESSION MANAGEMENT?
- Users don't give all information in one message
- We need to remember what was said before
- Multi-turn dialogs require context

EXAMPLE FLOW:
Turn 1: User: "I want to book an appointment"
        State: {action: "booking", entities: {}}
        
Turn 2: User: "Mental health consultation"
        State: {action: "booking", entities: {service_type: "Mental Health"}}
        
Turn 3: User: "Tomorrow at 2pm"
        State: {action: "booking", entities: {service_type: "...", date: "...", time: "..."}}

STORAGE:
- In-memory dict for development (fast)
- Could be replaced with Redis for production
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field, asdict
from config import IntentType


@dataclass
class Message:
    """Represents a single message in the conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    intent: Optional[str] = None
    sentiment: Optional[str] = None
    entities: Optional[dict] = None


@dataclass  
class Session:
    """
    Represents a user's conversation session.
    
    Tracks:
    - Conversation history
    - Current action being performed
    - Collected entities for that action
    - Session metadata
    """
    session_id: str
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    # Conversation history
    messages: List[Message] = field(default_factory=list)
    
    # Current action state (for multi-turn dialogs)
    current_action: Optional[str] = None  # e.g., "booking_appointment"
    action_step: int = 0  # Which step of the action flow
    collected_entities: Dict[str, Any] = field(default_factory=dict)
    
    # Escalation tracking
    escalation_requested: bool = False
    failed_attempts: int = 0  # For frustration detection
    
    # Session config
    expires_at: datetime = field(default_factory=lambda: datetime.now() + timedelta(hours=1))
    
    def add_message(
        self, 
        role: str, 
        content: str, 
        intent: Optional[str] = None,
        sentiment: Optional[str] = None,
        entities: Optional[dict] = None
    ):
        """Add a message to the conversation history."""
        self.messages.append(Message(
            role=role,
            content=content,
            intent=intent,
            sentiment=sentiment,
            entities=entities
        ))
        self.updated_at = datetime.now()
    
    def get_history(self, last_n: int = 10) -> List[dict]:
        """Get recent conversation history for context."""
        recent = self.messages[-last_n:]
        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent
        ]
    
    def start_action(self, action_name: str):
        """Start a new action flow (e.g., booking)."""
        self.current_action = action_name
        self.action_step = 0
        self.collected_entities = {}
    
    def update_entities(self, entities: dict):
        """Update collected entities for current action. Set value to None to remove a key."""
        for key, value in entities.items():
            if value is None:
                # Remove the key if value is explicitly None
                self.collected_entities.pop(key, None)
            else:
                self.collected_entities[key] = value
    
    def next_step(self):
        """Move to next step in action flow."""
        self.action_step += 1
    
    def complete_action(self):
        """Mark current action as complete."""
        self.current_action = None
        self.action_step = 0
        # Keep entities for reference, don't clear
    
    def cancel_action(self):
        """Cancel current action."""
        self.current_action = None
        self.action_step = 0
        self.collected_entities = {}
    
    def increment_failures(self):
        """Track repeated failures for escalation."""
        self.failed_attempts += 1
    
    def reset_failures(self):
        """Reset failure count on successful interaction."""
        self.failed_attempts = 0
    
    def is_expired(self) -> bool:
        """Check if session has expired."""
        return datetime.now() > self.expires_at
    
    def to_dict(self) -> dict:
        """Convert session to dictionary for serialization."""
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "message_count": len(self.messages),
            "current_action": self.current_action,
            "action_step": self.action_step,
            "collected_entities": self.collected_entities,
            "escalation_requested": self.escalation_requested,
            "failed_attempts": self.failed_attempts
        }


class SessionManager:
    """
    Manages user sessions for the chatbot.
    
    Features:
    - Create/retrieve sessions by ID
    - Track conversation history per session
    - Manage action state for multi-turn dialogs
    - Auto-expire old sessions
    """
    
    # How many failures before suggesting escalation
    ESCALATION_THRESHOLD = 3
    
    def __init__(self):
        """Initialize the session manager."""
        self._sessions: Dict[str, Session] = {}
        print("✅ Session Manager initialized")
    
    def create_session(self, session_id: Optional[str] = None) -> Session:
        """
        Create a new session.
        
        Args:
            session_id: Optional custom session ID (generates UUID if not provided)
            
        Returns:
            New Session object
        """
        if session_id is None:
            session_id = str(uuid.uuid4())[:8]
        
        session = Session(session_id=session_id)
        self._sessions[session_id] = session
        
        return session
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """
        Get an existing session by ID.
        
        Args:
            session_id: The session ID
            
        Returns:
            Session object or None if not found/expired
        """
        session = self._sessions.get(session_id)
        
        if session is None:
            return None
        
        if session.is_expired():
            del self._sessions[session_id]
            return None
        
        return session
    
    def get_or_create_session(self, session_id: str) -> Session:
        """
        Get existing session or create new one.
        
        Args:
            session_id: The session ID
            
        Returns:
            Session object (existing or new)
        """
        session = self.get_session(session_id)
        if session is None:
            session = self.create_session(session_id)
        return session
    
    def delete_session(self, session_id: str):
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
    
    def cleanup_expired(self):
        """Remove all expired sessions."""
        expired = [
            sid for sid, session in self._sessions.items()
            if session.is_expired()
        ]
        for sid in expired:
            del self._sessions[sid]
    
    def should_escalate(self, session: Session) -> bool:
        """
        Check if session should be escalated to human.
        
        Returns True if:
        - User explicitly requested escalation
        - Too many failed attempts (frustration)
        """
        if session.escalation_requested:
            return True
        if session.failed_attempts >= self.ESCALATION_THRESHOLD:
            return True
        return False
    
    def get_active_session_count(self) -> int:
        """Get count of active (non-expired) sessions."""
        self.cleanup_expired()
        return len(self._sessions)
    
    def get_all_sessions(self) -> List[dict]:
        """Get all active sessions as dictionaries."""
        self.cleanup_expired()
        return [session.to_dict() for session in self._sessions.values()]


# Singleton instance
_session_manager = None

def get_session_manager() -> SessionManager:
    """Get the singleton SessionManager instance."""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager


if __name__ == "__main__":
    print("=" * 60)
    print("Session Management - Test")
    print("=" * 60)
    
    manager = get_session_manager()
    
    # Create a session
    session = manager.create_session("test-user-123")
    print(f"\n📝 Created session: {session.session_id}")
    
    # Simulate a conversation
    session.add_message("user", "I want to book an appointment", intent=IntentType.ACTION_REQUEST)
    session.start_action("booking_appointment")
    print(f"   Started action: {session.current_action}")
    
    session.add_message("assistant", "What type of consultation do you need?")
    session.add_message("user", "Mental health please", entities={"service_type": "Mental Health"})
    session.update_entities({"service_type": "Mental Health Consultation"})
    session.next_step()
    print(f"   Collected entities: {session.collected_entities}")
    
    session.add_message("assistant", "When would you like to schedule it?")
    session.add_message("user", "Tomorrow at 2pm", entities={"date": "tomorrow", "time": "2pm"})
    session.update_entities({"date": "2025-01-06", "time": "2pm"})
    session.next_step()
    print(f"   Collected entities: {session.collected_entities}")
    
    # Get history
    print(f"\n📜 Conversation history:")
    for msg in session.get_history():
        print(f"   {msg['role']}: {msg['content']}")
    
    # Session stats
    print(f"\n📊 Session state: {session.to_dict()}")
    print(f"   Active sessions: {manager.get_active_session_count()}")
