"""
Backend Internationalization (i18n) Module
==========================================
Provides:
1. Language detection (Arabic vs English)
2. Translations for all static responses
3. Helper functions for bilingual support

The chatbot responds in the same language as the user's message.
"""

import re
from typing import Dict, Any

# Arabic Unicode ranges
ARABIC_PATTERN = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')


def detect_language(text: str) -> str:
    """
    Detect if the text is primarily Arabic or English.
    
    Args:
        text: The text to analyze
        
    Returns:
        'ar' for Arabic, 'en' for English
    """
    if not text:
        return 'en'
    
    # Count Arabic characters
    arabic_chars = len(ARABIC_PATTERN.findall(text))
    total_chars = len(text.replace(' ', ''))
    
    if total_chars == 0:
        return 'en'
    
    # If more than 30% Arabic characters, consider it Arabic
    arabic_ratio = arabic_chars / total_chars
    
    return 'ar' if arabic_ratio > 0.3 else 'en'


# ============================================================================
# TRANSLATIONS DICTIONARY
# ============================================================================

TRANSLATIONS = {
    # -------------------------------------------------------------------------
    # GREETINGS
    # -------------------------------------------------------------------------
    'greeting_1': {
        'en': "Hello! Welcome to ESAAL. I'm here to help you with consultations and appointments. How can I assist you today?",
        'ar': "مرحباً! أهلاً بك في إسأل. أنا هنا لمساعدتك في الاستشارات والمواعيد. كيف يمكنني مساعدتك اليوم؟"
    },
    'greeting_2': {
        'en': "Hi there! Welcome to ESAAL. I can help you with information about our services or book an appointment. What would you like to do?",
        'ar': "أهلاً! مرحباً بك في إسأل. يمكنني مساعدتك بمعلومات عن خدماتنا أو حجز موعد. ماذا تريد أن تفعل؟"
    },
    'greeting_3': {
        'en': "Welcome to ESAAL! I'm your virtual assistant. You can ask me about our services, or I can help you schedule a consultation.",
        'ar': "مرحباً بك في إسأل! أنا مساعدك الافتراضي. يمكنك سؤالي عن خدماتنا، أو يمكنني مساعدتك في جدولة استشارة."
    },
    
    # -------------------------------------------------------------------------
    # ESCALATION
    # -------------------------------------------------------------------------
    'escalation_message': {
        'en': """I'm connecting you to our support team. Here's how you can reach us:
📧 Email: support@esaal.me
📞 Phone: +1-800-ESAAL (available 24/7)
💬 Live Chat: A human agent will join this conversation shortly.""",
        'ar': """أقوم بتوصيلك بفريق الدعم لدينا. إليك كيفية التواصل معنا:
📧 البريد الإلكتروني: support@esaal.me
📞 الهاتف: +1-800-ESAAL (متاح على مدار الساعة)
💬 الدردشة المباشرة: سينضم إليك وكيل بشري قريباً."""
    },
    
    # -------------------------------------------------------------------------
    # BOOKING CANCELLATION
    # -------------------------------------------------------------------------
    'booking_cancelled': {
        'en': "No problem! I've cancelled the booking. Is there anything else I can help you with?",
        'ar': "لا مشكلة! لقد ألغيت الحجز. هل هناك شيء آخر يمكنني مساعدتك به؟"
    },
    
    # -------------------------------------------------------------------------
    # SERVICE SELECTION
    # -------------------------------------------------------------------------
    'ask_service': {
        'en': """I'd be happy to help you book an appointment! 

What type of consultation are you looking for? We offer:
{services_list}""",
        'ar': """يسعدني مساعدتك في حجز موعد!

ما نوع الاستشارة التي تبحث عنها؟ نحن نقدم:
{services_list}"""
    },
    
    # -------------------------------------------------------------------------
    # DATE SELECTION
    # -------------------------------------------------------------------------
    'ask_date_with_availability': {
        'en': "Great choice! For {service}, we have availability on: {dates}\n\nWhat date works best for you?",
        'ar': "اختيار رائع! لـ{service}، لدينا مواعيد متاحة في: {dates}\n\nأي تاريخ يناسبك؟"
    },
    'ask_date_generic': {
        'en': "I'll look for available {service} slots. What date would you prefer?",
        'ar': "سأبحث عن مواعيد متاحة لـ{service}. أي تاريخ تفضل؟"
    },
    'date_not_available': {
        'en': """I'm sorry, we don't have any available slots for {service} on {date}.

We have availability on these dates: **{dates_list}**

Please choose one of these dates.""",
        'ar': """عذراً، ليس لدينا مواعيد متاحة لـ{service} في {date}.

لدينا مواعيد متاحة في: **{dates_list}**

يرجى اختيار أحد هذه التواريخ."""
    },
    'no_slots_for_service': {
        'en': "I'm sorry, we don't have any available slots for {service} at the moment.",
        'ar': "عذراً، ليس لدينا مواعيد متاحة لـ{service} حالياً."
    },
    
    # -------------------------------------------------------------------------
    # TIME SELECTION
    # -------------------------------------------------------------------------
    'ask_time_with_availability': {
        'en': "On {date}, we have these times available: {times}\n\nWhat time works for you?",
        'ar': "في {date}، لدينا هذه الأوقات المتاحة: {times}\n\nأي وقت يناسبك؟"
    },
    'ask_time_generic': {
        'en': "What time would you prefer on {date}?",
        'ar': "أي وقت تفضل في {date}؟"
    },
    
    # -------------------------------------------------------------------------
    # CONTACT INFORMATION
    # -------------------------------------------------------------------------
    'ask_contact_all': {
        'en': """Perfect! I found a slot for {service} on {date} at {time}.

To finalize your booking, please provide:
{needed_list}""",
        'ar': """ممتاز! وجدت موعداً لـ{service} في {date} الساعة {time}.

لإتمام حجزك، يرجى تقديم:
{needed_list}"""
    },
    'ask_contact_remaining': {
        'en': """Thanks! I still need:
{needed_list}

Please provide the missing information.""",
        'ar': """شكراً! ما زلت بحاجة إلى:
{needed_list}

يرجى تقديم المعلومات المفقودة."""
    },
    'contact_name': {
        'en': "• **Full Name**",
        'ar': "• **الاسم الكامل**"
    },
    'contact_email': {
        'en': "• **Email Address** (for confirmation)",
        'ar': "• **البريد الإلكتروني** (للتأكيد)"
    },
    'contact_phone': {
        'en': "• **Phone Number** (for reminders)",
        'ar': "• **رقم الهاتف** (للتذكير)"
    },
    
    # -------------------------------------------------------------------------
    # CONFIRMATION
    # -------------------------------------------------------------------------
    'ask_confirmation': {
        'en': """📋 **Please confirm your booking details:**

**Appointment:**
• Service: {service}
• Date: {date}
• Time: {time}

**Your Information:**
• Name: {name}
• Email: {email}
• Phone: {phone}

Please type **"confirm"** to finalize your booking, or **"cancel"** to start over.""",
        'ar': """📋 **يرجى تأكيد تفاصيل حجزك:**

**الموعد:**
• الخدمة: {service}
• التاريخ: {date}
• الوقت: {time}

**معلوماتك:**
• الاسم: {name}
• البريد الإلكتروني: {email}
• الهاتف: {phone}

اكتب **"تأكيد"** لإتمام الحجز، أو **"إلغاء"** للبدء من جديد."""
    },
    'additional_help': {
        'en': "What additional information can I help you with for your booking?",
        'ar': "ما المعلومات الإضافية التي يمكنني مساعدتك بها لحجزك؟"
    },
    
    # -------------------------------------------------------------------------
    # BOOKING COMPLETION
    # -------------------------------------------------------------------------
    'booking_success': {
        'en': """🎉 **Your appointment has been confirmed!**

📅 **Appointment Details:**
• Service: {service}
• Date & Time: {datetime}

👤 **Your Information:**
• Name: {name}
• Email: {email}
• Phone: {phone}

{email_status}

Is there anything else I can help you with?""",
        'ar': """🎉 **تم تأكيد موعدك!**

📅 **تفاصيل الموعد:**
• الخدمة: {service}
• التاريخ والوقت: {datetime}

👤 **معلوماتك:**
• الاسم: {name}
• البريد الإلكتروني: {email}
• الهاتف: {phone}

{email_status}

هل هناك شيء آخر يمكنني مساعدتك به؟"""
    },
    'email_sent': {
        'en': "📧 A confirmation email has been sent to **{email}**.",
        'ar': "📧 تم إرسال بريد التأكيد إلى **{email}**."
    },
    'email_pending': {
        'en': "📧 We'll send you a confirmation email shortly.",
        'ar': "📧 سنرسل لك بريد التأكيد قريباً."
    },
    
    # -------------------------------------------------------------------------
    # BOOKING ERRORS
    # -------------------------------------------------------------------------
    'slot_not_found': {
        'en': """I couldn't find a slot matching your exact preferences.

However, I found this available slot:
📅 {slot}

Would you like me to book this instead? Please type **"confirm"** to proceed.""",
        'ar': """لم أجد موعداً يطابق تفضيلاتك بالضبط.

لكن وجدت هذا الموعد المتاح:
📅 {slot}

هل تريدني أن أحجز هذا بدلاً من ذلك؟ اكتب **"تأكيد"** للمتابعة."""
    },
    'no_slots_available': {
        'en': "I'm sorry, there are no available slots for {service} at the moment. Would you like to try a different service or date?",
        'ar': "عذراً، لا توجد مواعيد متاحة لـ{service} حالياً. هل تريد تجربة خدمة أو تاريخ مختلف؟"
    },
    'booking_failed': {
        'en': "I'm sorry, there was an issue booking your appointment: {error}. Let's try again. What service would you like?",
        'ar': "عذراً، حدثت مشكلة في حجز موعدك: {error}. دعنا نحاول مرة أخرى. ما الخدمة التي تريدها؟"
    },
    
    # -------------------------------------------------------------------------
    # RAG SYSTEM
    # -------------------------------------------------------------------------
    'rag_error': {
        'en': "I apologize, but I'm experiencing high demand right now. Please try again in a minute.",
        'ar': "أعتذر، لكنني أواجه ضغطاً عالياً حالياً. يرجى المحاولة مرة أخرى بعد دقيقة."
    },
    
    # -------------------------------------------------------------------------
    # BOOKING MANAGEMENT
    # -------------------------------------------------------------------------
    'ask_booking_id': {
        'en': "Please provide your booking reference ID (e.g., ESL-A3F7K2):",
        'ar': "يرجى تقديم رقم مرجع الحجز الخاص بك (مثل: ESL-A3F7K2):"
    },
    'booking_found': {
        'en': """📋 **Booking Details for {booking_id}:**

• **Service:** {service}
• **Date & Time:** {datetime}
• **Name:** {name}
• **Status:** ✓ Confirmed""",
        'ar': """📋 **تفاصيل الحجز {booking_id}:**

• **الخدمة:** {service}
• **التاريخ والوقت:** {datetime}
• **الاسم:** {name}
• **الحالة:** ✓ مؤكد"""
    },
    'booking_not_found': {
        'en': "❌ Sorry, I couldn't find a booking with reference **{booking_id}**. Please check the ID and try again.",
        'ar': "❌ عذراً، لم أجد حجزاً بالرقم المرجعي **{booking_id}**. يرجى التحقق من الرقم والمحاولة مرة أخرى."
    },
    'confirm_cancel': {
        'en': """⚠️ Are you sure you want to cancel this booking?

📅 **{service}**
🕐 **{datetime}**

This action cannot be undone.""",
        'ar': """⚠️ هل أنت متأكد من إلغاء هذا الحجز؟

📅 **{service}**
🕐 **{datetime}**

لا يمكن التراجع عن هذا الإجراء."""
    },
    'booking_cancelled': {
        'en': """✓ **Booking Cancelled Successfully!**

Your appointment for **{service}** on **{datetime}** has been cancelled.

The slot is now available for others. Would you like to book a new appointment?""",
        'ar': """✓ **تم إلغاء الحجز بنجاح!**

تم إلغاء موعدك لـ**{service}** في **{datetime}**.

الموعد الآن متاح للآخرين. هل تريد حجز موعد جديد؟"""
    },
    'cancel_aborted': {
        'en': "✓ Okay, your booking has been kept. Is there anything else I can help you with?",
        'ar': "✓ حسناً، تم الاحتفاظ بحجزك. هل هناك شيء آخر يمكنني مساعدتك به؟"
    },
    'booking_already_cancelled': {
        'en': "This booking has already been cancelled.",
        'ar': "هذا الحجز تم إلغاؤه بالفعل."
    },
}


def get_text(key: str, lang: str = 'en', **kwargs) -> str:
    """
    Get translated text for a key.
    
    Args:
        key: Translation key
        lang: Language code ('en' or 'ar')
        **kwargs: Format parameters for the translated string
        
    Returns:
        Translated and formatted string
    """
    if key not in TRANSLATIONS:
        print(f"⚠️ Missing translation key: {key}")
        return key
    
    translation = TRANSLATIONS[key].get(lang, TRANSLATIONS[key].get('en', key))
    
    if kwargs:
        try:
            return translation.format(**kwargs)
        except KeyError as e:
            print(f"⚠️ Missing format parameter {e} for key: {key}")
            return translation
    
    return translation


def get_greetings(lang: str = 'en') -> list:
    """Get all greeting messages for a language."""
    return [
        get_text('greeting_1', lang),
        get_text('greeting_2', lang),
        get_text('greeting_3', lang)
    ]


# ============================================================================
# SERVICE TYPE TRANSLATIONS
# ============================================================================
SERVICE_TRANSLATIONS = {
    # English -> Arabic
    'Mental Health Consultation': 'استشارة الصحة النفسية',
    'Nutrition Consultation': 'استشارة التغذية',
    'Family Counseling': 'الاستشارات الأسرية',
    'General Medical Consultation': 'استشارة طبية عامة',
    'Wellness Coaching': 'التدريب على العافية',
    # Common variations
    'Mental Health': 'الصحة النفسية',
    'Nutrition': 'التغذية',
    'Family': 'الأسرة',
    'Medical': 'الطب',
    'Wellness': 'العافية',
}

# Reverse mapping: Arabic -> English
SERVICE_TRANSLATIONS_REVERSE = {v: k for k, v in SERVICE_TRANSLATIONS.items()}


def translate_service(service: str, lang: str = 'en') -> str:
    """
    Translate a service name to the target language.
    
    Args:
        service: Service name (in English or Arabic)
        lang: Target language ('en' or 'ar')
        
    Returns:
        Translated service name
    """
    if lang == 'ar':
        # Translate to Arabic
        return SERVICE_TRANSLATIONS.get(service, service)
    else:
        # Translate to English (in case input is Arabic)
        return SERVICE_TRANSLATIONS_REVERSE.get(service, service)


def translate_services_list(services: list, lang: str = 'en') -> list:
    """
    Translate a list of service names to the target language.
    
    Args:
        services: List of service names
        lang: Target language ('en' or 'ar')
        
    Returns:
        List of translated service names
    """
    return [translate_service(s, lang) for s in services]


# Confirmation words by language
CONFIRMATION_WORDS = {
    'en': ['yes', 'confirm', 'ok', 'okay', 'sure', 'proceed', 'book it'],
    'ar': ['نعم', 'تأكيد', 'موافق', 'حسناً', 'أكيد', 'تابع', 'احجز']
}

CANCELLATION_WORDS = {
    'en': ['no', 'cancel', 'stop', 'nevermind', 'never mind'],
    'ar': ['لا', 'إلغاء', 'الغاء', 'توقف', 'لا شكرا']
}


def is_confirmation(message: str, lang: str = None) -> bool:
    """Check if message is a confirmation in any language."""
    message_lower = message.lower().strip()
    
    # Check both languages
    for words in CONFIRMATION_WORDS.values():
        if message_lower in words:
            return True
    return False


def is_cancellation(message: str, lang: str = None) -> bool:
    """Check if message is a cancellation in any language."""
    message_lower = message.lower().strip()
    
    # Check both languages
    for words in CANCELLATION_WORDS.values():
        if message_lower in words:
            return True
    return False


if __name__ == "__main__":
    # Test language detection
    test_messages = [
        ("Hello, I want to book an appointment", "en"),
        ("مرحباً، أريد حجز موعد", "ar"),
        ("What services do you offer?", "en"),
        ("ما هي الخدمات التي تقدمونها؟", "ar"),
        ("Hi", "en"),
        ("أهلاً", "ar"),
    ]
    
    print("Language Detection Test")
    print("=" * 50)
    
    for message, expected in test_messages:
        detected = detect_language(message)
        status = "✅" if detected == expected else "❌"
        print(f"{status} '{message[:30]}...' -> {detected} (expected: {expected})")
    
    print("\n" + "=" * 50)
    print("Translation Test")
    print("=" * 50)
    
    print("\nEnglish Greeting:")
    print(get_text('greeting_1', 'en'))
    
    print("\nArabic Greeting:")
    print(get_text('greeting_1', 'ar'))
    
    print("\nEnglish booking success with params:")
    print(get_text('booking_success', 'en', 
                   service="Mental Health",
                   datetime="Dec 30, 2024 at 10:00 AM",
                   name="John Doe",
                   email="john@example.com",
                   phone="+1234567890",
                   email_status="Email sent!"))
