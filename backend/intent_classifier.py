"""
Intent Classification Module
=============================
Classifies user messages into categories to determine the appropriate response:

INTENT TYPES:
1. KNOWLEDGE_BASE - Questions that can be answered from the KB
   Example: "What services do you offer?"
   
2. ACTION_REQUEST - User wants to perform an action (like booking)
   Example: "I want to schedule an appointment"
   
3. HUMAN_ESCALATION - User is frustrated or needs human help
   Example: "I want to talk to a real person"
   
4. GREETING - Simple greetings
   Example: "Hello", "Hi there"
   
5. UNKNOWN - Can't determine intent
"""

import re
from typing import Tuple
from google import genai
from google.genai import types
import time

from config import GOOGLE_API_KEY, GEMINI_MODEL, IntentType, SentimentType, ContextConfig


# Configure Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)


class IntentClassifier:
    """
    Classifies user messages by intent and sentiment.
    
    Uses a combination of:
    1. Rule-based pattern matching (fast, no API)
    2. LLM-based classification (for complex cases)
    """
    
    # Keywords for rule-based classification (fast, no API calls)
    GREETING_PATTERNS = [
        r'^(hi|hello|hey|greetings|good\s*(morning|afternoon|evening)|howdy|)[\s!?.]*$',
        r'^(what\'s up|sup|yo|hiya)[\s!?.]*$',
    ]
    
    # Keywords for action requests - must have an ACTION VERB to be an action request
    ACTION_VERBS = [
        'book', 'schedule', 'appointment', 'reserve', 'cancel',
        'reschedule', 'change', 'update', 'modify', 'register'
    ]
    
    # Phrases that indicate knowledge queries, NOT action requests
    KNOWLEDGE_INDICATORS = [
        'know', 'learn', 'tell me', 'what is', 'what are', 'how does',
        'explain', 'information', 'about', 'details', 'understand'
    ]
    
    ESCALATION_KEYWORDS = [
        'human', 'agent', 'real person', 'speak to someone',
        'manager', 'supervisor', 'representative', 'customer service',
        'talk to a person', 'connect me to', 'transfer me',
        'frustrated', 'angry', 'upset', 'useless', 'terrible',
        'this is ridiculous', 'not working', 'hate this'
    ]
    
    FRUSTRATED_PATTERNS = [
        r'!{2,}',  # Multiple exclamation marks
        r'\b(terrible|awful|horrible|useless|stupid|worst)\b',
        r'\b(can\'t|won\'t|doesn\'t work|broken|bug)\b.*\b(again|still|always)\b',
    ]
    
    def __init__(self):
        """Initialize the classifier."""
        self.model_name = GEMINI_MODEL
        print("✅ Intent Classifier initialized")
    
    def classify(self, message: str, chat_history: list = None) -> Tuple[str, str, float]:
        """
        Classify a user message using LLM with conversation context.
        
        Args:
            message: The user's message
            chat_history: List of previous messages [{"role": "user/assistant", "content": "..."}]
            
        Returns:
            Tuple of (intent, sentiment, confidence)
        """
        message_lower = message.lower().strip()
        
        # Only use greeting shortcut for first message (no history)
        if not chat_history and self._is_greeting(message_lower):
            return IntentType.GREETING, SentimentType.POSITIVE, 0.95
        
        # Use LLM with full context for intelligent classification
        try:
            return self._classify_with_llm(message, chat_history or [])
        except Exception as e:
            print(f"⚠️ LLM classification failed, using fallback: {e}")
            return self._classify_with_rules(message_lower)
    
    def _classify_with_llm(self, message: str, chat_history: list) -> Tuple[str, str, float]:
        """Use LLM with conversation context for intelligent intent classification."""
        
        # Build conversation context
        context = ""
        if chat_history:
            context = "Recent conversation:\n"
            # Use centralized config for history length
            for msg in chat_history[-ContextConfig.HISTORY_MESSAGES:]:
                role = "User" if msg.get("role") == "user" else "Bot"
                context += f"{role}: {msg.get('content', '')}\n"
            context += "\n"
        
        prompt = f"""You are classifying messages for a health consultation booking chatbot.

{context}Current user message: "{message}"

Based on the CONVERSATION CONTEXT, classify this message:

Categories:
1. ACTION_REQUEST - User wants to book/schedule a NEW appointment OR is responding to a booking question (like naming a service, giving a date/time, confirming)
2. MANAGE_BOOKING - User wants to CHECK, VIEW, CANCEL, MODIFY, EDIT, RESCHEDULE, or UPDATE an EXISTING appointment/booking they already made
3. KNOWLEDGE_BASE - User is asking a question OR saying thanks/bye/goodbye (acknowledgments and closings)
4. HUMAN_ESCALATION - User explicitly asks for human help OR is clearly frustrated
5. GREETING - ONLY for starting conversations: hello, hi, hey, good morning. NOT for "thanks", "bye", "goodbye" (those go to KNOWLEDGE_BASE)

CRITICAL RULES:
- "I want to book an appointment" → ACTION_REQUEST (new booking)
- "I want to cancel my appointment" → MANAGE_BOOKING (existing booking)
- "Check my booking" → MANAGE_BOOKING
- "Edit my reservation" → MANAGE_BOOKING
- "Update my appointment" → MANAGE_BOOKING
- If bot just asked a booking question and user answers → ACTION_REQUEST
- Random off-topic questions → KNOWLEDGE_BASE

Sentiment: POSITIVE, NEUTRAL, NEGATIVE, or FRUSTRATED

Reply ONLY with: CATEGORY|SENTIMENT|CONFIDENCE
Example: MANAGE_BOOKING|NEUTRAL|0.95"""

        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=30
            )
        )
        
        parts = response.text.strip().split('|')
        if len(parts) >= 2:
            intent_str = parts[0].strip().upper()
            sentiment_str = parts[1].strip().lower()
            confidence = float(parts[2]) if len(parts) > 2 else 0.85
            
            # Map to our constants
            intent_map = {
                'KNOWLEDGE_BASE': IntentType.KNOWLEDGE_BASE,
                'ACTION_REQUEST': IntentType.ACTION_REQUEST,
                'MANAGE_BOOKING': IntentType.MANAGE_BOOKING,
                'HUMAN_ESCALATION': IntentType.HUMAN_ESCALATION,
                'GREETING': IntentType.GREETING,
            }
            sentiment_map = {
                'positive': SentimentType.POSITIVE,
                'neutral': SentimentType.NEUTRAL,
                'negative': SentimentType.NEGATIVE,
                'frustrated': SentimentType.FRUSTRATED,
            }
            
            return (
                intent_map.get(intent_str, IntentType.KNOWLEDGE_BASE),
                sentiment_map.get(sentiment_str, SentimentType.NEUTRAL),
                min(confidence, 1.0)
            )
        
        # If parsing failed, default to knowledge base
        return IntentType.KNOWLEDGE_BASE, SentimentType.NEUTRAL, 0.70
    
    def _classify_with_rules(self, message_lower: str) -> Tuple[str, str, float]:
        """Fallback rule-based classification when LLM fails."""
        # Check for escalation signals
        if self._needs_escalation(message_lower):
            sentiment = self._detect_sentiment(message_lower)
            return IntentType.HUMAN_ESCALATION, sentiment, 0.90
        
        # Check for action keywords
        if self._is_action_request(message_lower):
            return IntentType.ACTION_REQUEST, SentimentType.NEUTRAL, 0.85
        
        # Default to knowledge base
        sentiment = self._detect_sentiment(message_lower)
        return IntentType.KNOWLEDGE_BASE, sentiment, 0.70
    
    def _is_greeting(self, message: str) -> bool:
        """Check if message is a simple greeting."""
        for pattern in self.GREETING_PATTERNS:
            if re.match(pattern, message, re.IGNORECASE):
                return True
        return len(message.split()) <= 3 and any(
            greet in message for greet in ['hi', 'hello', 'hey']
        )
    
    def _is_knowledge_query(self, message: str) -> bool:
        """Check if user is asking for information (not an action)."""
        # If message contains knowledge indicators, it's likely a question
        has_knowledge_indicator = any(indicator in message for indicator in self.KNOWLEDGE_INDICATORS)
        # But only if it doesn't also have action verbs
        has_action_verb = any(verb in message for verb in self.ACTION_VERBS)
        return has_knowledge_indicator and not has_action_verb
    
    def _is_action_request(self, message: str) -> bool:
        """Check if user wants to perform an action."""
        # Must contain an action verb to be considered an action request
        return any(verb in message for verb in self.ACTION_VERBS)
    
    def _needs_escalation(self, message: str) -> bool:
        """Check if user should be escalated to human."""
        # Check explicit escalation keywords
        if any(keyword in message for keyword in self.ESCALATION_KEYWORDS):
            return True
        
        # Check frustration patterns
        for pattern in self.FRUSTRATED_PATTERNS:
            if re.search(pattern, message, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_sentiment(self, message: str) -> str:
        """Detect sentiment using simple rules."""
        positive_words = ['thanks', 'thank you', 'great', 'good', 'excellent', 'love', 'helpful', 'perfect', 'awesome']
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'angry', 'frustrated', 'disappointed', 'wrong', 'problem']
        
        pos_count = sum(1 for word in positive_words if word in message)
        neg_count = sum(1 for word in negative_words if word in message)
        
        # Check for frustrated patterns
        for pattern in self.FRUSTRATED_PATTERNS:
            if re.search(pattern, message, re.IGNORECASE):
                return SentimentType.FRUSTRATED
        
        if neg_count > pos_count:
            return SentimentType.NEGATIVE
        elif pos_count > neg_count:
            return SentimentType.POSITIVE
        else:
            return SentimentType.NEUTRAL



# Singleton instance
_classifier_instance = None

def get_intent_classifier() -> IntentClassifier:
    """Get the singleton IntentClassifier instance."""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = IntentClassifier()
    return _classifier_instance


if __name__ == "__main__":
    print("=" * 60)
    print("Intent Classification - Test")
    print("=" * 60)
    
    classifier = get_intent_classifier()
    
    test_messages = [
        "Hello!",
        "Hi there, how are you?",
        "What services do you offer?",
        "I want to book an appointment",
        "Can I schedule a consultation for tomorrow?",
        "This is frustrating! Nothing works!!",
        "I need to speak to a human please",
        "What are your prices?",
        "Thanks for your help!",
        "Cancel my appointment"
    ]
    
    for msg in test_messages:
        intent, sentiment, confidence = classifier.classify(msg)
        print(f"\n📝 \"{msg}\"")
        print(f"   Intent: {intent} | Sentiment: {sentiment} | Confidence: {confidence:.2f}")
