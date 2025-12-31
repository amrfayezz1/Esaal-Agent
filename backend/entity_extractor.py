"""
Entity Extraction Module
=========================
Extracts structured information from user messages.

WHAT ARE ENTITIES?
- Specific pieces of information in text that we need to capture
- For appointments: date, time, service type, name, email, phone

EXAMPLE:
Input:  "I want to book a mental health consultation for Tuesday at 2pm"
Output: {
    "service_type": "mental health consultation",
    "date": "Tuesday",
    "time": "2pm",
    "name": None,
    "email": None
}

APPROACH:
1. Use Gemini LLM to extract entities (most accurate)
2. Fall back to regex patterns if API fails
"""

import re
import json
from datetime import datetime, timedelta
from typing import Optional
from google import genai
from google.genai import types

from config import GOOGLE_API_KEY, GEMINI_MODEL
from i18n import SERVICE_TRANSLATIONS_REVERSE


# Configure Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)


class EntityExtractor:
    """
    Extracts entities from user messages for appointment booking.
    
    Entities extracted:
    - service_type: Type of consultation (mental health, nutrition, etc.)
    - date: Preferred date (can be relative like "tomorrow" or absolute)
    - time: Preferred time
    - name: Customer name
    - email: Customer email
    - phone: Customer phone number
    """
    
    # Known service types (from the appointments CSV)
    KNOWN_SERVICES = [
        "General Medical Consultation",
        "Mental Health Consultation", 
        "Nutrition Consultation",
        "Family Counseling",
        "Wellness Coaching"
    ]
    
    # Arabic service names mapped to English
    KNOWN_SERVICES_AR = {
        'استشارة الصحة النفسية': 'Mental Health Consultation',
        'استشارة التغذية': 'Nutrition Consultation',
        'الاستشارات الأسرية': 'Family Counseling',
        'استشارة طبية عامة': 'General Medical Consultation',
        'التدريب على العافية': 'Wellness Coaching',
        # Partial matches
        'الصحة النفسية': 'Mental Health Consultation',
        'صحة نفسية': 'Mental Health Consultation',
        'التغذية': 'Nutrition Consultation',
        'تغذية': 'Nutrition Consultation',
        'أسرية': 'Family Counseling',
        'الأسرة': 'Family Counseling',
        'طبية': 'General Medical Consultation',
        'عافية': 'Wellness Coaching',
    }
    
    # Regex patterns for common entities
    EMAIL_PATTERN = r'[\w\.-]+@[\w\.-]+\.\w+'
    PHONE_PATTERN = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}'
    TIME_PATTERN = r'\b(\d{1,2})\s*[:\.]?\s*(\d{2})?\s*(am|pm|AM|PM)?\b|\b(morning|afternoon|evening|noon)\b'
    BOOKING_ID_PATTERN = r'\b(ESL-[A-Z0-9]{6})\b'
    
    def __init__(self):
        """Initialize the entity extractor."""
        self.model_name = GEMINI_MODEL
        print("✅ Entity Extractor initialized")
    
    def extract(self, message: str, chat_history: list = None) -> dict:
        """
        Extract entities from a user message, considering conversation context.
        
        Args:
            message: The user's message
            chat_history: Optional list of previous messages for context
            
        Returns:
            dict with extracted entities (values are None if not found)
        """
        # Start with empty entities
        entities = {
            "service_type": None,
            "date": None,
            "time": None,
            "customer_name": None,
            "customer_email": None,
            "customer_phone": None,
            "booking_id": None
        }
        
        # Check for booking ID first (simple regex, very reliable)
        booking_id_match = re.search(self.BOOKING_ID_PATTERN, message.upper())
        if booking_id_match:
            entities["booking_id"] = booking_id_match.group(1)
        
        # Try LLM extraction first (most accurate)
        try:
            llm_entities = self._extract_with_llm(message, chat_history)
            entities.update({k: v for k, v in llm_entities.items() if v})
        except Exception as e:
            print(f"⚠️ LLM extraction failed, using regex: {e}")
            # Fall back to regex
            regex_entities = self._extract_with_regex(message)
            entities.update({k: v for k, v in regex_entities.items() if v})
        
        # Normalize date if extracted
        if entities["date"]:
            entities["date"] = self._normalize_date(entities["date"])
        
        # Normalize Arabic service names to English for database lookup
        if entities["service_type"]:
            entities["service_type"] = self._normalize_service(entities["service_type"])
        
        return entities
    
    def _normalize_service(self, service: str) -> str:
        """
        Normalize service name to English for database lookup.
        Arabic service names are converted to their English equivalents.
        """
        # Check if it's an Arabic service name
        if service in self.KNOWN_SERVICES_AR:
            return self.KNOWN_SERVICES_AR[service]
        
        # Check in the global reverse translations
        if service in SERVICE_TRANSLATIONS_REVERSE:
            return SERVICE_TRANSLATIONS_REVERSE[service]
        
        # Try partial matching for Arabic
        for ar_name, en_name in self.KNOWN_SERVICES_AR.items():
            if ar_name in service or service in ar_name:
                return en_name
        
        return service
    
    def _extract_with_llm(self, message: str, chat_history: list = None) -> dict:
        """Use Gemini to extract entities, considering conversation context."""
        
        # Build context from chat history if available
        context_section = ""
        if chat_history:
            context_section = "=== CONVERSATION CONTEXT ===\n"
            for msg in chat_history[-4:]:  # Last 4 messages for context
                role = "User" if msg.get("role") == "user" else "Assistant"
                context_section += f"{role}: {msg.get('content', '')}\n"
            context_section += "=== END CONTEXT ===\n\n"
        
        prompt = f"""{context_section}Extract appointment booking information from the user's current message.
IMPORTANT: Consider the conversation context above. If the user says "yes", "okay", "let's do that", etc., 
infer the service/date/time from what was just discussed in the context.

Current message: "{message}"

Return a JSON object with these fields (use null if not found or not inferable):
- service_type: Type of consultation (e.g., "Mental Health Consultation", "Nutrition Consultation")
- date: The date mentioned or implied (e.g., "tomorrow", "next Tuesday", "January 5")
- time: The time mentioned or implied (e.g., "2pm", "14:00", "afternoon")
- customer_name: Customer's name if mentioned
- customer_email: Email address if mentioned
- customer_phone: Phone number if mentioned

ONLY return valid JSON, nothing else. Example:
{{"service_type": "Mental Health Consultation", "date": "tomorrow", "time": "2pm", "customer_name": null, "customer_email": null, "customer_phone": null}}"""

        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=200
            )
        )
        
        # Parse JSON response
        response_text = response.text.strip()
        
        # Handle markdown code blocks
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        return json.loads(response_text)
    
    def _extract_with_regex(self, message: str) -> dict:
        """Fallback regex-based extraction."""
        entities = {}
        message_lower = message.lower()
        
        # Extract email
        email_match = re.search(self.EMAIL_PATTERN, message)
        if email_match:
            entities["customer_email"] = email_match.group()
        
        # Extract phone
        phone_match = re.search(self.PHONE_PATTERN, message)
        if phone_match:
            entities["customer_phone"] = phone_match.group()
        
        # Extract time
        time_match = re.search(self.TIME_PATTERN, message_lower)
        if time_match:
            entities["time"] = time_match.group()
        
        # Extract service type - check English first
        for service in self.KNOWN_SERVICES:
            if service.lower() in message_lower:
                entities["service_type"] = service
                break
        
        # If no English service found, check Arabic
        if "service_type" not in entities:
            for ar_service, en_service in self.KNOWN_SERVICES_AR.items():
                if ar_service in message:  # Arabic is case-insensitive but keep original check
                    entities["service_type"] = en_service  # Store English version for DB
                    break
        
        # Extract date keywords (English and Arabic)
        date_keywords = {
            "today": "today",
            "tomorrow": "tomorrow",
            "next week": "next week",
            "monday": "Monday",
            "tuesday": "Tuesday",
            "wednesday": "Wednesday",
            "thursday": "Thursday",
            "friday": "Friday",
            "saturday": "Saturday",
            "sunday": "Sunday",
            # Arabic date keywords
            "اليوم": "today",
            "غدا": "tomorrow",
            "غداً": "tomorrow",
            "بكرا": "tomorrow",
            "الأسبوع القادم": "next week",
        }
        
        for keyword, value in date_keywords.items():
            if keyword in message_lower:
                entities["date"] = value
                break
        
        return entities
    
    def _normalize_date(self, date_str: str) -> str:
        """
        Convert relative dates to absolute dates.
        
        Args:
            date_str: Date string like "tomorrow", "next Tuesday"
            
        Returns:
            Normalized date string (YYYY-MM-DD) or original if can't parse
        """
        today = datetime.now()
        date_lower = date_str.lower().strip()
        
        # Handle relative dates
        if date_lower == "today":
            return today.strftime("%Y-%m-%d")
        elif date_lower == "tomorrow":
            return (today + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # Handle day names
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        for i, day in enumerate(days):
            if day in date_lower:
                # Find next occurrence of this day
                days_ahead = i - today.weekday()
                if days_ahead <= 0:  # Target day already happened this week
                    days_ahead += 7
                if "next" in date_lower:
                    days_ahead += 7
                target_date = today + timedelta(days=days_ahead)
                return target_date.strftime("%Y-%m-%d")
        
        # Return original if can't parse
        return date_str
    
    def extract_missing(self, message: str, current_entities: dict) -> dict:
        """
        Extract only missing entities from a follow-up message.
        
        Args:
            message: The user's follow-up message
            current_entities: Already extracted entities
            
        Returns:
            Updated entities dict
        """
        new_entities = self.extract(message)
        
        # Only update None values
        for key, value in new_entities.items():
            if current_entities.get(key) is None and value is not None:
                current_entities[key] = value
        
        return current_entities


# Singleton instance
_extractor_instance = None

def get_entity_extractor() -> EntityExtractor:
    """Get the singleton EntityExtractor instance."""
    global _extractor_instance
    if _extractor_instance is None:
        _extractor_instance = EntityExtractor()
    return _extractor_instance


if __name__ == "__main__":
    print("=" * 60)
    print("Entity Extraction - Test")
    print("=" * 60)
    
    extractor = get_entity_extractor()
    
    test_messages = [
        "I want to book a mental health consultation for tomorrow at 2pm",
        "Can I schedule a nutrition appointment next Tuesday?",
        "Book me for January 5th at 10:00 AM, my email is john@example.com",
        "I need to see someone about family counseling",
        "Schedule an appointment please"
    ]
    
    for msg in test_messages:
        print(f"\n📝 \"{msg}\"")
        entities = extractor.extract(msg)
        print(f"   Extracted: {json.dumps(entities, indent=2)}")
