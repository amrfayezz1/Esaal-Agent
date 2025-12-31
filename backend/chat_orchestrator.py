"""
Chat Orchestrator Module
=========================
The main brain of the chatbot - orchestrates all components.

THIS IS THE CENTRAL HUB that:
1. Receives user messages
2. Classifies intent
3. Routes to appropriate handler:
   - Knowledge Base → RAG system
   - Action Request → Appointment dialog flow
   - Escalation → Human agent transfer
4. Extracts entities
5. Manages session state
6. Logs all messages
7. Returns response

DIALOG STATES for Appointment Booking:
- IDLE: No action in progress
- AWAITING_SERVICE: Asked for service type
- AWAITING_DATE: Asked for preferred date
- AWAITING_TIME: Asked for preferred time
- AWAITING_CONFIRMATION: Confirming booking details
- COMPLETE: Booking done
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

from config import IntentType, SentimentType, ContextConfig
from session_manager import get_session_manager, Session
from intent_classifier import get_intent_classifier
from entity_extractor import get_entity_extractor
from rag_chain import get_rag_chain
from appointment_manager import get_appointment_manager
from message_logger import get_logger
from email_service import get_email_service
from i18n import detect_language, get_text, get_greetings, is_confirmation, is_cancellation, translate_service


class BookingState(Enum):
    """States for the appointment booking dialog flow."""
    IDLE = "idle"
    AWAITING_SERVICE = "awaiting_service"
    AWAITING_DATE = "awaiting_date"
    AWAITING_TIME = "awaiting_time"
    AWAITING_NAME = "awaiting_name"
    AWAITING_EMAIL = "awaiting_email"
    AWAITING_PHONE = "awaiting_phone"
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    COMPLETE = "complete"
    # Booking management states
    AWAITING_BOOKING_ID = "awaiting_booking_id"
    CONFIRMING_CANCEL = "confirming_cancel"


@dataclass
class ChatResponse:
    """Structured response from the chat orchestrator."""
    message: str
    intent: str
    sentiment: str
    confidence: float
    action_taken: Optional[str] = None
    sources: Optional[list] = None
    booking_state: Optional[str] = None
    collected_entities: Optional[dict] = None
    escalated: bool = False
    quick_options: Optional[list] = None  # Clickable options for services/dates/times


class ChatOrchestrator:
    """
    The main chat orchestrator that ties all components together.
    
    Flow:
    1. Get/create session
    2. Classify intent
    3. Extract entities
    4. Route to handler
    5. Generate response
    6. Log everything
    7. Return response
    """

    def __init__(self):
        """Initialize all components."""
        self.session_manager = get_session_manager()
        self.intent_classifier = get_intent_classifier()
        self.entity_extractor = get_entity_extractor()
        self.rag_chain = get_rag_chain()
        self.appointment_manager = get_appointment_manager()
        self.logger = get_logger()
        self.email_service = get_email_service()
        
        import random
        self._random = random
        
        print("✅ Chat Orchestrator initialized")
    
    def chat(self, session_id: str, user_message: str, language: str = None) -> ChatResponse:
        """
        Process a user message and return a response.
        
        Args:
            session_id: Unique session identifier
            user_message: The user's message
            language: Language code ('en' or 'ar') from frontend. If None, detect from message.
            
        Returns:
            ChatResponse with message and metadata
        """
        # 1. Get or create session
        session = self.session_manager.get_or_create_session(session_id)
        
        # 2. Use language from frontend if provided, otherwise detect from message
        if language and language in ['en', 'ar']:
            lang = language
        else:
            lang = detect_language(user_message)
        session.language = lang  # Store for use in responses
        
        # Get conversation history for context (centralized config)
        chat_history = session.get_history(last_n=ContextConfig.HISTORY_MESSAGES)
        
        # 2. Classify intent with conversation context
        intent, sentiment, confidence = self.intent_classifier.classify(user_message, chat_history)
        
        # 3. Extract entities (with conversation context for better inference)
        entities = self.entity_extractor.extract(user_message, chat_history)
        
        # 4. Log user message
        self.logger.log_message(
            session_id=session_id,
            role="user",
            message=user_message,
            intent=intent,
            sentiment=sentiment,
            confidence_score=confidence
        )
        
        # 5. Add to session history
        session.add_message(
            role="user",
            content=user_message,
            intent=intent,
            sentiment=sentiment,
            entities=entities
        )
        
        # 6. Check for frustration/escalation
        if sentiment == SentimentType.FRUSTRATED:
            session.increment_failures()
        else:
            session.reset_failures()
        
        # 7. Route to appropriate handler based on LLM classification (with context)
        # The LLM now understands conversation context, so routing is simpler
        
        collected = session.collected_entities or {}
        lang = getattr(session, 'language', 'en')
        
        # FIRST: Check if we're waiting for cancel confirmation
        pending_cancel_id = collected.get("pending_cancel_id")
        if pending_cancel_id and not entities.get("booking_id"):
            # User is responding to a cancel confirmation
            response = self._handle_cancel_confirmation(session, user_message, pending_cancel_id)
        # Check if user provided a booking ID - handle booking management
        elif entities.get("booking_id"):
            # Check if there was a pending action (edit/check)
            pending_action = collected.get("pending_manage_action")
            if pending_action == "edit":
                # Inject "edit" into the message so edit flow triggers
                response = self._handle_booking_management(session, f"edit {entities.get('booking_id')}", entities)
            else:
                response = self._handle_booking_management(session, user_message, entities)
            # Clear pending action
            session.update_entities({"pending_manage_action": None})
        elif intent == IntentType.MANAGE_BOOKING:
            # User wants to manage existing booking but didn't provide ID
            # Store what they want to do
            message_lower = user_message.lower()
            if any(kw in message_lower for kw in ['edit', 'modify', 'change', 'update', 'reschedule']):
                session.update_entities({"pending_manage_action": "edit"})
            else:
                session.update_entities({"pending_manage_action": "check"})
            
            response = ChatResponse(
                message=get_text('ask_booking_id', lang),
                intent=IntentType.MANAGE_BOOKING,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.90,
                action_taken="asking_for_booking_id",
                booking_state=BookingState.AWAITING_BOOKING_ID.value
            )
        elif intent == IntentType.HUMAN_ESCALATION:
            response = self._handle_escalation(session)
        elif session.failed_attempts >= 3:
            response = self._handle_escalation(session)
            session.reset_failures()
        elif intent == IntentType.GREETING:
            response = self._handle_greeting(session)
        elif intent == IntentType.ACTION_REQUEST:
            # LLM classified as action (booking, responding to booking questions, etc.)
            response = self._handle_action(session, user_message, entities)
        elif intent == IntentType.KNOWLEDGE_BASE:
            response = self._handle_knowledge_query(session, user_message)
        else:
            # Default fallback
            response = self._handle_knowledge_query(session, user_message)
        
        # 8. Log assistant response
        self.logger.log_message(
            session_id=session_id,
            role="assistant",
            message=response.message,
            intent=response.intent,
            sentiment=SentimentType.POSITIVE,  # Bot is always positive
            confidence_score=1.0,
            escalated=response.escalated,
            action_taken=response.action_taken
        )
        
        # 9. Add assistant message to session
        session.add_message(role="assistant", content=response.message)
        
        return response
    
    def _handle_greeting(self, session: Session) -> ChatResponse:
        """Handle greeting messages."""
        lang = getattr(session, 'language', 'en')
        greetings = get_greetings(lang)
        greeting = self._random.choice(greetings)
        
        return ChatResponse(
            message=greeting,
            intent=IntentType.GREETING,
            sentiment=SentimentType.POSITIVE,
            confidence=0.95,
            action_taken="greeting"
        )
    
    def _handle_cancel_confirmation(self, session: Session, message: str, booking_id: str) -> ChatResponse:
        """Handle yes/no response to cancel confirmation."""
        lang = getattr(session, 'language', 'en')
        message_lower = message.lower().strip()
        
        # Check for yes/confirmation
        if is_confirmation(message_lower) or message_lower in ['yes', 'نعم', 'y']:
            # Execute the cancellation
            result = self.appointment_manager.cancel_booking_by_id(booking_id)
            
            # Clear ALL booking-related entities so user starts fresh
            session.update_entities({
                "pending_cancel_id": None,
                "pending_manage_action": None,
                "service_type": None,
                "date": None,
                "time": None,
                "customer_name": None,
                "customer_email": None,
                "customer_phone": None,
                "confirmed": None
            })
            session.complete_action()
            
            if result["success"]:
                appt = result["appointment"]
                return ChatResponse(
                    message=get_text('booking_cancelled', lang,
                                   service=translate_service(appt['specialization'], lang),
                                   datetime=appt['formatted']),
                    intent=IntentType.MANAGE_BOOKING,
                    sentiment=SentimentType.POSITIVE,
                    confidence=0.95,
                    action_taken="booking_cancelled_by_id"
                )
            else:
                return ChatResponse(
                    message=result.get("error", "Cancellation failed"),
                    intent=IntentType.MANAGE_BOOKING,
                    sentiment=SentimentType.NEUTRAL,
                    confidence=0.80,
                    action_taken="cancellation_failed"
                )
        else:
            # User declined cancellation
            session.update_entities({"pending_cancel_id": None})
            return ChatResponse(
                message=get_text('cancel_aborted', lang),
                intent=IntentType.MANAGE_BOOKING,
                sentiment=SentimentType.POSITIVE,
                confidence=0.95,
                action_taken="cancel_aborted"
            )
    
    def _handle_escalation(self, session: Session) -> ChatResponse:
        """Handle escalation to human agent."""
        session.escalation_requested = True
        lang = getattr(session, 'language', 'en')
        
        return ChatResponse(
            message=get_text('escalation_message', lang),
            intent=IntentType.HUMAN_ESCALATION,
            sentiment=SentimentType.NEUTRAL,
            confidence=0.90,
            action_taken="escalated_to_human",
            escalated=True
        )
    
    def _handle_booking_management(self, session: Session, message: str, entities: dict) -> ChatResponse:
        """Handle booking management - check, cancel, modify bookings by ID."""
        lang = getattr(session, 'language', 'en')
        booking_id = entities.get("booking_id")
        message_lower = message.lower()
        
        # Look up the booking
        booking = self.appointment_manager.get_booking_by_id(booking_id)
        
        if not booking:
            return ChatResponse(
                message=get_text('booking_not_found', lang, booking_id=booking_id),
                intent=IntentType.MANAGE_BOOKING,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.90,
                action_taken="booking_not_found"
            )
        
        # Check if user wants to cancel
        cancel_keywords = ['cancel', 'إلغاء', 'الغاء', 'delete', 'remove']
        wants_cancel = any(kw in message_lower for kw in cancel_keywords)
        
        # Check if user wants to edit/modify
        edit_keywords = ['edit', 'modify', 'change', 'update', 'reschedule', 'تعديل', 'تغيير']
        wants_edit = any(kw in message_lower for kw in edit_keywords)
        
        if wants_cancel:
            # User wants to cancel - ask for confirmation
            session.update_entities({"pending_cancel_id": booking_id})
            
            quick_options = [
                {"label": "✓ Yes, Cancel" if lang == 'en' else "✓ نعم، إلغاء", "value": "yes"},
                {"label": "✗ Keep it" if lang == 'en' else "✗ احتفظ به", "value": "no"}
            ]
            
            return ChatResponse(
                message=get_text('confirm_cancel', lang, 
                               service=translate_service(booking['specialization'], lang),
                               datetime=booking['formatted']),
                intent=IntentType.MANAGE_BOOKING,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.90,
                action_taken="confirm_cancel_request",
                booking_state=BookingState.CONFIRMING_CANCEL.value,
                quick_options=quick_options
            )
        
        if wants_edit:
            # User wants to edit - explain they need to cancel and rebook
            session.update_entities({"pending_cancel_id": booking_id})
            
            quick_options = [
                {"label": "❌ Cancel & Rebook" if lang == 'en' else "❌ إلغاء وإعادة الحجز", "value": "yes"},
                {"label": "✓ Keep Booking" if lang == 'en' else "✓ الاحتفاظ بالحجز", "value": "no"}
            ]
            
            if lang == 'ar':
                message_text = f"""📝 **تعديل الحجز {booking_id}**

تفاصيل الحجز الحالية:
• **الخدمة:** {translate_service(booking['specialization'], lang)}
• **التاريخ والوقت:** {booking['formatted']}
• **الاسم:** {booking.get('customer_name', 'N/A')}

⚠️ لتغيير موعدك، يجب إلغاء هذا الحجز وإنشاء حجز جديد.

هل تريد إلغاء هذا الحجز وحجز موعد جديد؟"""
            else:
                message_text = f"""📝 **Modify Booking {booking_id}**

Current booking details:
• **Service:** {translate_service(booking['specialization'], lang)}
• **Date & Time:** {booking['formatted']}
• **Name:** {booking.get('customer_name', 'N/A')}

⚠️ To modify your appointment, you'll need to cancel this booking and create a new one.

Would you like to cancel and book a new appointment?"""
            
            return ChatResponse(
                message=message_text,
                intent=IntentType.MANAGE_BOOKING,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.90,
                action_taken="confirm_cancel_for_reschedule",
                booking_state=BookingState.CONFIRMING_CANCEL.value,
                quick_options=quick_options
            )
        
        # Otherwise, just show booking details
        quick_options = [
            {"label": "❌ Cancel Booking" if lang == 'en' else "❌ إلغاء الحجز", "value": f"cancel {booking_id}"},
            {"label": "✓ That's all" if lang == 'en' else "✓ هذا كل شيء", "value": "thanks"}
        ]
        
        return ChatResponse(
            message=get_text('booking_found', lang,
                           booking_id=booking_id,
                           service=translate_service(booking['specialization'], lang),
                           datetime=booking['formatted'],
                           name=booking.get('customer_name', 'N/A')),
            intent=IntentType.MANAGE_BOOKING,
            sentiment=SentimentType.POSITIVE,
            confidence=0.95,
            action_taken="booking_found",
            booking_state="showing_booking_details",
            quick_options=quick_options
        )
    
    def _is_booking_response(self, message: str, entities: dict) -> bool:
        """
        Check if the user's message is a response to booking questions
        (providing info) rather than asking a new question.
        """
        message_lower = message.lower().strip()
        
        # If entities were extracted, user is providing booking info
        if any(v is not None for v in entities.values()):
            return True
        
        # Check for confirmation/cancellation words
        if message_lower in ['yes', 'no', 'confirm', 'cancel', 'ok', 'okay', 'sure']:
            return True
        
        # Check if message mentions any of our services
        services = ['mental health', 'nutrition', 'family', 'medical', 'wellness', 'counseling']
        if any(service in message_lower for service in services):
            return True
        
        # Short messages without question words are likely responses
        question_words = ['what', 'how', 'why', 'when', 'where', 'which', 'who', 'can', 'do', 'does', 'is', 'are']
        is_short = len(message.split()) <= 5
        has_question = any(message_lower.startswith(q) or f" {q} " in f" {message_lower} " for q in question_words)
        
        if is_short and not has_question:
            return True
        
        return False
    
    def _handle_knowledge_query(self, session: Session, query: str) -> ChatResponse:
        """Handle knowledge base queries using RAG."""
        lang = getattr(session, 'language', 'en')
        
        result = self.rag_chain.generate_response(
            user_message=query,
            chat_history=session.get_history(last_n=ContextConfig.HISTORY_MESSAGES),
            lang=lang
        )
        
        return ChatResponse(
            message=result["response"],
            intent=IntentType.KNOWLEDGE_BASE,
            sentiment=SentimentType.NEUTRAL,
            confidence=0.85,
            action_taken="rag_query",
            sources=result.get("sources")
        )
    
    def _handle_action(
        self, 
        session: Session, 
        message: str, 
        entities: dict
    ) -> ChatResponse:
        """Handle action requests (booking appointments)."""
        
        message_lower = message.lower().strip()
        collected = session.collected_entities or {}
        lang = getattr(session, 'language', 'en')
        
        # Check for cancellation of booking flow (not existing booking)
        if is_cancellation(message_lower):
            session.complete_action()
            return ChatResponse(
                message=get_text('booking_cancelled', lang),
                intent=IntentType.ACTION_REQUEST,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.95,
                action_taken="booking_flow_cancelled"
            )
        
        # Check for confirmation (only if we're awaiting it) - bilingual
        if is_confirmation(message_lower):
            # Check if we have all info except confirmation
            missing = self._get_missing_booking_info(collected)
            if missing == ["confirmation"]:
                # User confirmed, mark as confirmed
                session.update_entities({"confirmed": True})
                collected = session.collected_entities
        
        # Check for negation - user saying they DON'T want something
        negation_patterns = ["don't want", "dont want", "do not want", "not ", "لا اريد", "لا أريد", "مش عايز"]
        is_negation = any(pattern in message_lower for pattern in negation_patterns)
        
        if is_negation:
            # User is rejecting something - clear the relevant entity and re-ask
            if collected.get("service_type") and not collected.get("date"):
                # Rejecting service type
                session.update_entities({"service_type": None})
                return self._ask_for_missing_info(session, session.collected_entities, ["service_type"])
            elif collected.get("date") and not collected.get("time"):
                # Rejecting date
                session.update_entities({"date": None})
                return self._ask_for_missing_info(session, session.collected_entities, ["date"])
        
        # Start new booking if not already in progress
        # IMPORTANT: Do this BEFORE updating entities, otherwise start_action clears them!
        if not session.current_action:
            session.start_action("booking_appointment")
        
        # Update collected entities from the message
        session.update_entities(entities)
        
        # Validate and normalize service_type to match our known services
        if entities.get("service_type"):
            extracted_service = entities.get("service_type").lower()
            known_services = self.appointment_manager.get_specializations()
            matched_service = None
            
            # Try to match the extracted service to a known one
            for service in known_services:
                if extracted_service in service.lower() or service.lower() in extracted_service:
                    matched_service = service
                    break
            
            if matched_service:
                session.update_entities({"service_type": matched_service})
            # If no match found, keep the extracted value - it might still work with partial matching
        
        # Handle special case: user provides just their name as a response
        if not entities.get("customer_name") and collected.get("service_type") and collected.get("date") and collected.get("time") and not collected.get("customer_name"):
            # User is likely providing their name
            if len(message.split()) <= 4 and "@" not in message and not any(c.isdigit() for c in message):
                session.update_entities({"customer_name": message.strip()})
        
        # Handle special case: user provides just their phone as a response
        if not entities.get("customer_phone") and collected.get("customer_email") and not collected.get("customer_phone"):
            # Check if message looks like a phone number
            import re
            phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}'
            if re.match(phone_pattern, message.replace(" ", "")):
                session.update_entities({"customer_phone": message.strip()})
        
        collected = session.collected_entities
        
        # VALIDATE: Check if selected date has available slots
        if collected.get("service_type") and collected.get("date") and not collected.get("time"):
            service = collected.get("service_type")
            date = collected.get("date")
            
            # Check if this date has any available slots
            available = self.appointment_manager.get_available_slots(
                specialization=service,
                date=date
            )
            
            if not available:
                # This date has no available slots - reset it and show alternatives
                session.update_entities({"date": None})
                collected = session.collected_entities
                lang = getattr(session, 'language', 'en')
                translated_service = translate_service(service, lang)
                
                # Get dates that DO have availability
                all_available = self.appointment_manager.get_available_slots(specialization=service)
                if all_available:
                    dates = set()
                    for slot in all_available:
                        date_part = slot["date_time"].split(" ")[0]
                        dates.add(date_part)
                    dates_list = ", ".join(sorted(dates)[:7])
                    message = get_text('date_not_available', lang, service=translated_service, date=date, dates_list=dates_list)
                else:
                    message = get_text('no_slots_for_service', lang, service=translated_service)
                
                return ChatResponse(
                    message=message,
                    intent=IntentType.ACTION_REQUEST,
                    sentiment=SentimentType.NEUTRAL,
                    confidence=0.90,
                    action_taken="date_not_available",
                    booking_state="awaiting_date",
                    collected_entities=collected
                )
        
        # Check what we still need
        missing = self._get_missing_booking_info(collected)
        
        if not missing:
            # We have everything including confirmation, complete the booking
            return self._complete_booking(session, collected)
        
        # Ask for the next missing piece
        return self._ask_for_missing_info(session, collected, missing)
    
    def _get_missing_booking_info(self, collected: dict) -> list:
        """Check what information is still needed for booking."""
        missing = []
        
        # First, collect appointment details
        if not collected.get("service_type"):
            missing.append("service_type")
        if not collected.get("date"):
            missing.append("date")
        if not collected.get("time"):
            missing.append("time")
        
        # Then, collect contact information
        if not collected.get("customer_name"):
            missing.append("customer_name")
        if not collected.get("customer_email"):
            missing.append("customer_email")
        if not collected.get("customer_phone"):
            missing.append("customer_phone")
        
        # Finally, require explicit confirmation
        if not collected.get("confirmed"):
            missing.append("confirmation")
        
        return missing
    
    def _ask_for_missing_info(
        self, 
        session: Session, 
        collected: dict, 
        missing: list
    ) -> ChatResponse:
        """Generate a response asking for missing information."""
        
        next_needed = missing[0]
        lang = getattr(session, 'language', 'en')
        quick_options = None  # Will hold clickable options
        
        # Check if we need any contact details (name, email, phone)
        contact_fields = ["customer_name", "customer_email", "customer_phone"]
        missing_contact = [f for f in contact_fields if f in missing]
        
        if next_needed == "service_type":
            # Show available services (translated to user's language)
            services = self.appointment_manager.get_specializations()
            translated_services = [translate_service(s, lang) for s in services]
            services_list = "\n".join([f"• {s}" for s in translated_services])
            message = get_text('ask_service', lang, services_list=services_list)
            
            # Build quick options for services
            quick_options = [
                {"label": translate_service(s, lang), "value": translate_service(s, lang)}
                for s in services
            ]
            
        elif next_needed == "date":
            service = collected.get("service_type", "consultation")
            translated_service = translate_service(service, lang)
            
            # Show available dates for this service
            available = self.appointment_manager.get_available_slots(
                specialization=service
            )
            
            if available:
                dates = set()
                for slot in available[:10]:
                    date_part = slot["date_time"].split(" ")[0]
                    dates.add(date_part)
                sorted_dates = sorted(dates)[:5]
                dates_list = ", ".join(sorted_dates)
                message = get_text('ask_date_with_availability', lang, service=translated_service, dates=dates_list)
                
                # Build quick options for dates
                quick_options = [
                    {"label": d, "value": d}
                    for d in sorted_dates
                ]
            else:
                message = get_text('ask_date_generic', lang, service=translated_service)
            
        elif next_needed == "time":
            service = collected.get("service_type")
            date = collected.get("date")
            
            # Show available times for this date
            available = self.appointment_manager.get_available_slots(
                specialization=service,
                date=date
            )
            
            if available:
                times = [slot["date_time"].split(" ")[1] for slot in available if " " in slot["date_time"]]
                unique_times = list(dict.fromkeys(times[:5]))  # Remove duplicates, keep order
                times_list = ", ".join(unique_times)
                message = get_text('ask_time_with_availability', lang, date=date, times=times_list)
                
                # Build quick options for times
                quick_options = [
                    {"label": t, "value": t}
                    for t in unique_times
                ]
            else:
                message = get_text('ask_time_generic', lang, date=date)
        
        elif next_needed in contact_fields:
            # Ask for ALL missing contact details at once
            service = collected.get("service_type")
            translated_service = translate_service(service, lang)
            date = collected.get("date")
            time = collected.get("time")
            
            # Build the list of what we still need
            needed_items = []
            if "customer_name" in missing_contact:
                needed_items.append(get_text('contact_name', lang))
            if "customer_email" in missing_contact:
                needed_items.append(get_text('contact_email', lang))
            if "customer_phone" in missing_contact:
                needed_items.append(get_text('contact_phone', lang))
            
            needed_list = "\n".join(needed_items)
            
            if len(missing_contact) == 3:
                # All contact details missing - first time asking
                message = get_text('ask_contact_all', lang, service=translated_service, date=date, time=time, needed_list=needed_list)
            else:
                # Some contact details already provided, ask for remaining
                message = get_text('ask_contact_remaining', lang, needed_list=needed_list)
        
        elif next_needed == "confirmation":
            # Show complete booking summary for confirmation
            service = collected.get("service_type")
            translated_service = translate_service(service, lang)
            date = collected.get("date")
            time = collected.get("time")
            name = collected.get("customer_name")
            email = collected.get("customer_email")
            phone = collected.get("customer_phone")
            
            message = get_text('ask_confirmation', lang, 
                              service=translated_service, date=date, time=time,
                              name=name, email=email, phone=phone)
            
            # Build quick options for confirmation
            confirm_label = "تأكيد" if lang == 'ar' else "Confirm"
            cancel_label = "إلغاء" if lang == 'ar' else "Cancel"
            quick_options = [
                {"label": f"✓ {confirm_label}", "value": confirm_label},
                {"label": f"✗ {cancel_label}", "value": cancel_label}
            ]
        
        else:
            message = get_text('additional_help', lang)
        
        return ChatResponse(
            message=message,
            intent=IntentType.ACTION_REQUEST,
            sentiment=SentimentType.NEUTRAL,
            confidence=0.90,
            action_taken=f"asking_for_{next_needed}",
            booking_state=f"awaiting_{next_needed}",
            collected_entities=collected,
            quick_options=quick_options
        )
    
    def _complete_booking(self, session: Session, collected: dict) -> ChatResponse:
        """Complete the booking after user confirmation - save to CSV and send email."""
        
        service = collected.get("service_type")
        date = collected.get("date")
        time = collected.get("time")
        customer_name = collected.get("customer_name")
        customer_email = collected.get("customer_email")
        customer_phone = collected.get("customer_phone")
        lang = getattr(session, 'language', 'en')
        translated_service = translate_service(service, lang)
        
        # Find a matching slot
        slot = self.appointment_manager.find_matching_slot(
            specialization=service,
            date=date,
            time=time
        )
        
        if not slot:
            # No matching slot found - reset confirmation and ask for alternatives
            session.update_entities({"confirmed": None})
            available = self.appointment_manager.get_available_slots(specialization=service)
            
            if available:
                alt_slot = available[0]
                message = get_text('slot_not_found', lang, slot=alt_slot['formatted'])
                return ChatResponse(
                    message=message,
                    intent=IntentType.ACTION_REQUEST,
                    sentiment=SentimentType.NEUTRAL,
                    confidence=0.85,
                    action_taken="offering_alternative",
                    booking_state="awaiting_confirmation",
                    collected_entities=collected
                )
            else:
                return ChatResponse(
                    message=get_text('no_slots_available', lang, service=translated_service),
                    intent=IntentType.ACTION_REQUEST,
                    sentiment=SentimentType.NEUTRAL,
                    confidence=0.80,
                    action_taken="no_slots_available"
                )
        
        # Book the slot in the CSV
        result = self.appointment_manager.book_slot(
            date_time=slot["date_time"],
            specialization=slot["specialization"],
            customer_name=customer_name,
            customer_email=customer_email,
            customer_phone=customer_phone
        )
        
        if result["success"]:
            appt = result["appointment"]
            booking_id = result.get("booking_id", "")
            
            # Send confirmation email with booking ID
            email_result = self.email_service.send_booking_confirmation(
                customer_email=customer_email,
                customer_name=customer_name,
                customer_phone=customer_phone,
                specialization=appt['specialization'],
                date_time=slot["date_time"],
                formatted_datetime=appt['formatted'],
                booking_id=booking_id
            )
            
            # Complete the action
            session.complete_action()
            
            # Build success message with booking ID
            if email_result["success"]:
                email_status = get_text('email_sent', lang, email=customer_email)
            else:
                email_status = get_text('email_pending', lang)
            
            message = get_text('booking_success', lang,
                              service=translate_service(appt['specialization'], lang),
                              datetime=appt['formatted'],
                              name=customer_name,
                              email=customer_email,
                              phone=customer_phone,
                              email_status=email_status)
            
            # Add booking ID to message
            if booking_id:
                if lang == 'ar':
                    message += f"\n\n🔑 **رقم الحجز:** {booking_id}\nاحتفظ بهذا الرقم لإدارة موعدك."
                else:
                    message += f"\n\n🔑 **Your Booking Reference:** {booking_id}\nSave this code to manage your appointment."
            
            return ChatResponse(
                message=message,
                intent=IntentType.ACTION_REQUEST,
                sentiment=SentimentType.POSITIVE,
                confidence=0.95,
                action_taken="booking_confirmed",
                booking_state="complete",
                collected_entities=collected
            )
        else:
            # Reset confirmation to allow retry
            session.update_entities({"confirmed": None})
            return ChatResponse(
                message=get_text('booking_failed', lang, error=result.get('error')),
                intent=IntentType.ACTION_REQUEST,
                sentiment=SentimentType.NEUTRAL,
                confidence=0.80,
                action_taken="booking_failed"
            )


# Singleton instance
_orchestrator = None

def get_chat_orchestrator() -> ChatOrchestrator:
    """Get the singleton ChatOrchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = ChatOrchestrator()
    return _orchestrator


if __name__ == "__main__":
    print("=" * 60)
    print("Chat Orchestrator - Interactive Test")
    print("=" * 60)
    
    orchestrator = get_chat_orchestrator()
    session_id = "test-session"
    
    print("\nType 'quit' to exit\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() == 'quit':
                break
            if not user_input:
                continue
            
            response = orchestrator.chat(session_id, user_input)
            print(f"\n🤖 Bot: {response.message}")
            print(f"   [Intent: {response.intent} | Action: {response.action_taken}]")
            if response.collected_entities:
                print(f"   [Entities: {response.collected_entities}]")
            print()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")
