/**
 * ESAAL Chatbot - Frontend JavaScript
 * Handles chat widget functionality and API communication
 */

// Configuration
const CONFIG = {
    API_URL: 'http://localhost:8000',
    SESSION_KEY: 'esaal_session_id',
    POPUP_DELAY: 3000, // 3 seconds delay for popup
    NOTIFICATION_SOUND: true, // Enable/disable notification sound
};

/**
 * Get translation from i18n system
 * @param {string} key - Translation key path
 * @returns {string} Translated text
 */
function t(key) {
    if (window.i18n && window.i18n.getTranslation) {
        return window.i18n.getTranslation(key);
    }
    return key; // fallback to key if i18n not loaded
}

/**
 * Get current language from i18n system
 * @returns {string} Language code ('en' or 'ar')
 */
function getCurrentLanguage() {
    if (window.i18n && window.i18n.getCurrentLanguage) {
        return window.i18n.getCurrentLanguage();
    }
    return 'en'; // fallback to English
}

// DOM Elements
const elements = {
    chatFab: document.getElementById('chat-fab'),
    chatWidget: document.getElementById('chat-widget'),
    chatPopup: document.getElementById('chat-popup'),
    chatMessages: document.getElementById('chat-messages'),
    chatInput: document.getElementById('chat-input'),
    chatSend: document.getElementById('chat-send'),
    chatMinimize: document.getElementById('chat-minimize'),
    chatRestart: document.getElementById('chat-restart'),
    chatTtsToggle: document.getElementById('chat-tts-toggle'),
    popupClose: document.querySelector('.popup-close'),
    chatIcon: document.querySelector('.chat-icon'),
    closeIcon: document.querySelector('.close-icon'),
};

// State
let isWidgetOpen = false;
let isLoading = false;
let sessionId = null;
let ttsEnabled = false; // Text-to-Speech toggle state

/**
 * Initialize the chatbot
 */
function init() {
    // Always create a NEW session on page load (fresh start)
    sessionId = createNewSession();

    // Attach event listeners
    attachEventListeners();

    // Show popup after delay
    setTimeout(showPopup, CONFIG.POPUP_DELAY);

    console.log('💬 ESAAL Chatbot initialized with session:', sessionId);
}

/**
 * Create a new session ID (always fresh)
 */
function createNewSession() {
    const id = 'session-' + Date.now() + '-' + Math.random().toString(36).substring(2, 6);
    return id;
}

/**
 * Restart the chat (new session, clear messages)
 */
function restartChat() {
    // Create new session
    sessionId = createNewSession();

    // Clear chat messages
    elements.chatMessages.innerHTML = '';

    // Add fresh welcome message
    addWelcomeMessage();

    console.log('🔄 Chat restarted with new session:', sessionId);
}

/**
 * Start booking flow - opens chat and sends booking message
 */
function startBookingFlow() {
    // Restart chat for fresh session
    sessionId = createNewSession();
    elements.chatMessages.innerHTML = '';

    // Open the widget
    openWidget();

    // Send the booking message after a short delay to let widget open
    setTimeout(() => {
        sendQuickReply(t('chat.messages.bookAppointment'));
    }, 300);

    console.log('📅 Started booking flow');
}

/**
 * Attach all event listeners
 */
function attachEventListeners() {
    // FAB click - toggle widget
    elements.chatFab.addEventListener('click', toggleWidget);

    // Minimize button
    elements.chatMinimize.addEventListener('click', closeWidget);

    // Restart button
    elements.chatRestart.addEventListener('click', restartChat);

    // Popup close - stop propagation to prevent opening widget
    elements.popupClose.addEventListener('click', (e) => {
        e.stopPropagation();
        hidePopup();
    });

    // Clicking on popup opens the widget (except close button)
    elements.chatPopup.addEventListener('click', openWidget);

    // Book consultation button - start booking flow
    const bookBtn = document.getElementById('book-consultation-btn');
    if (bookBtn) {
        bookBtn.addEventListener('click', startBookingFlow);
    }

    // Send message
    elements.chatSend.addEventListener('click', sendMessage);

    // Enter key to send (Shift+Enter for new line)
    elements.chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Auto-expand textarea as user types
    elements.chatInput.addEventListener('input', () => {
        autoExpandTextarea();
    });

    // TTS toggle button
    elements.chatTtsToggle.addEventListener('click', toggleTTS);
}

/**
 * Auto-expand the textarea based on content
 */
function autoExpandTextarea() {
    const textarea = elements.chatInput;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

/**
 * Show the popup notification
 */
function showPopup() {
    if (!isWidgetOpen) {
        elements.chatPopup.classList.remove('hidden');
        playNotificationSound();
    }
}

/**
 * Hide the popup notification
 */
function hidePopup() {
    elements.chatPopup.classList.add('hidden');
}

/**
 * Toggle the chat widget open/closed
 */
function toggleWidget() {
    if (isWidgetOpen) {
        closeWidget();
    } else {
        openWidget();
    }
}

/**
 * Open the chat widget
 */
function openWidget() {
    isWidgetOpen = true;
    elements.chatWidget.classList.remove('hidden');
    elements.chatPopup.classList.add('hidden');
    elements.chatIcon.classList.add('hidden');
    elements.closeIcon.classList.remove('hidden');
    elements.chatInput.focus();

    // Add welcome message with quick replies if empty
    if (elements.chatMessages.children.length === 0) {
        addWelcomeMessage();
    }
}

/**
 * Add welcome message with quick reply buttons
 */
function addWelcomeMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    messageDiv.id = 'welcome-message';
    messageDiv.innerHTML = t('chat.welcome');
    elements.chatMessages.appendChild(messageDiv);

    // Add quick reply buttons
    addQuickReplies([
        { text: t('chat.quickReplies.bookAppointment'), message: t('chat.messages.bookAppointment') },
        { text: t('chat.quickReplies.learnServices'), message: t('chat.messages.learnServices') },
        { text: t('chat.quickReplies.talkToHuman'), message: t('chat.messages.talkToHuman') }
    ]);

    scrollToBottom();
}

/**
 * Update welcome message when language changes
 */
function updateWelcomeMessage() {
    const welcomeMsg = document.getElementById('welcome-message');
    if (welcomeMsg) {
        welcomeMsg.innerHTML = t('chat.welcome');
    }

    // Also update quick replies if they exist and no other messages
    const chatMessages = document.getElementById('chat-messages');
    if (chatMessages && chatMessages.children.length <= 2) {
        // Only welcome message and possibly quick replies
        const quickReplies = chatMessages.querySelector('.quick-replies');
        if (quickReplies) {
            quickReplies.remove();
            addQuickReplies([
                { text: t('chat.quickReplies.bookAppointment'), message: t('chat.messages.bookAppointment') },
                { text: t('chat.quickReplies.learnServices'), message: t('chat.messages.learnServices') },
                { text: t('chat.quickReplies.talkToHuman'), message: t('chat.messages.talkToHuman') }
            ]);
        }
    }
}

// Expose updateWelcomeMessage globally for i18n to call
window.updateWelcomeMessage = updateWelcomeMessage;

/**
 * Add quick reply buttons
 */
function addQuickReplies(replies) {
    const container = document.createElement('div');
    container.className = 'quick-replies';

    replies.forEach(reply => {
        const button = document.createElement('button');
        button.className = 'quick-reply-btn';
        button.textContent = reply.text;
        button.addEventListener('click', () => {
            // Remove quick replies after clicking
            container.remove();
            // Send the message
            sendQuickReply(reply.message);
        });
        container.appendChild(button);
    });

    elements.chatMessages.appendChild(container);
}

/**
 * Send a quick reply message
 */
async function sendQuickReply(message) {
    addUserMessage(message);
    showTypingIndicator();
    isLoading = true;

    try {
        const response = await fetch(`${CONFIG.API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                message: message,
                language: getCurrentLanguage()
            }),
        });

        const data = await response.json();
        removeTypingIndicator();
        addBotMessage(data.message, data.quick_options);
    } catch (error) {
        removeTypingIndicator();
        addBotMessage(t('chat.errors.connectionError'));
    } finally {
        isLoading = false;
    }
}

/**
 * Close the chat widget
 */
function closeWidget() {
    isWidgetOpen = false;
    elements.chatWidget.classList.add('hidden');
    elements.chatIcon.classList.remove('hidden');
    elements.closeIcon.classList.add('hidden');
}

/**
 * Send a message to the chatbot
 */
async function sendMessage() {
    const message = elements.chatInput.value.trim();

    if (!message || isLoading) return;

    // Add user message to chat
    addUserMessage(message);
    elements.chatInput.value = '';
    elements.chatInput.style.height = 'auto'; // Reset textarea height

    // Show typing indicator
    showTypingIndicator();
    isLoading = true;
    elements.chatSend.disabled = true;

    try {
        const response = await fetch(`${CONFIG.API_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: sessionId,
                message: message,
                language: getCurrentLanguage()
            }),
        });

        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const data = await response.json();

        // Remove typing indicator and add response
        removeTypingIndicator();
        addBotMessage(data.message, data.quick_options);

        // Handle escalation
        if (data.escalated) {
            console.log('🚨 User escalated to human agent');
        }

    } catch (error) {
        console.error('Error sending message:', error);
        removeTypingIndicator();
        addBotMessage(t('chat.errors.connectionErrorLong'));
    } finally {
        isLoading = false;
        elements.chatSend.disabled = false;
    }
}

/**
 * Add a user message to the chat
 */
function addUserMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user';

    const textSpan = document.createElement('span');
    textSpan.className = 'message-text';
    textSpan.textContent = text;

    const timeSpan = document.createElement('span');
    timeSpan.className = 'message-time';
    timeSpan.textContent = getTimeString();

    messageDiv.appendChild(textSpan);
    messageDiv.appendChild(timeSpan);
    elements.chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Add a bot message to the chat
 * @param {string} text - Message text
 * @param {Array} quickOptions - Optional array of {label, value} for clickable buttons
 */
function addBotMessage(text, quickOptions = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';

    // Handle markdown-like formatting
    const formattedText = formatMessage(text);

    const textSpan = document.createElement('span');
    textSpan.className = 'message-text';
    textSpan.innerHTML = formattedText;

    const timeSpan = document.createElement('span');
    timeSpan.className = 'message-time';
    timeSpan.textContent = getTimeString();

    messageDiv.appendChild(textSpan);
    messageDiv.appendChild(timeSpan);
    elements.chatMessages.appendChild(messageDiv);

    // Add quick option buttons if provided
    if (quickOptions && quickOptions.length > 0) {
        addQuickOptionButtons(quickOptions);
    }

    scrollToBottom();

    // Play notification sound
    playNotificationSound();

    // Speak message if TTS is enabled
    speakMessage(text);
}

/**
 * Add quick option buttons for dates, times, services, etc.
 * @param {Array} options - Array of {label, value} objects
 */
function addQuickOptionButtons(options) {
    const container = document.createElement('div');
    container.className = 'quick-options';

    options.forEach(option => {
        const button = document.createElement('button');
        button.className = 'quick-option-btn';
        button.textContent = option.label;
        button.addEventListener('click', () => {
            // Remove all quick option containers when one is clicked
            document.querySelectorAll('.quick-options').forEach(el => el.remove());
            // Send the value as a message
            sendQuickReply(option.value);
        });
        container.appendChild(button);
    });

    elements.chatMessages.appendChild(container);
}

/**
 * Format message text (simple markdown support)
 */
function formatMessage(text) {
    // Convert line breaks to <br>
    let formatted = text.replace(/\n/g, '<br>');

    // Bold text **text**
    formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

    // Bullet points
    formatted = formatted.replace(/• /g, '• ');

    return formatted;
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot typing';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;
    elements.chatMessages.appendChild(typingDiv);
    scrollToBottom();
}

/**
 * Remove typing indicator
 */
function removeTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

/**
 * Scroll chat to bottom
 */
function scrollToBottom() {
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

/**
 * Get current time as HH:MM string
 */
function getTimeString() {
    const now = new Date();
    const hours = now.getHours().toString().padStart(2, '0');
    const minutes = now.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
}

/**
 * Play a subtle notification sound using Web Audio API
 */
function playNotificationSound() {
    if (!CONFIG.NOTIFICATION_SOUND) return;

    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();

        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);

        // Subtle, pleasant notification tone
        oscillator.frequency.value = 800;
        oscillator.type = 'sine';

        // Quick fade in/out for a soft sound
        gainNode.gain.setValueAtTime(0, audioContext.currentTime);
        gainNode.gain.linearRampToValueAtTime(0.1, audioContext.currentTime + 0.05);
        gainNode.gain.linearRampToValueAtTime(0, audioContext.currentTime + 0.15);

        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.15);
    } catch (e) {
        // Audio not supported or blocked, silently ignore
        console.log('Notification sound not available');
    }
}

/**
 * Toggle Text-to-Speech on/off
 */
function toggleTTS() {
    ttsEnabled = !ttsEnabled;
    updateTTSButton();

    // Stop any ongoing speech when disabling
    if (!ttsEnabled) {
        speechSynthesis.cancel();
    }

    console.log(`🔊 TTS ${ttsEnabled ? 'enabled' : 'disabled'}`);
}

/**
 * Update TTS button icon based on state
 */
function updateTTSButton() {
    const icon = elements.chatTtsToggle.querySelector('i');
    if (ttsEnabled) {
        icon.className = 'fa-solid fa-volume-high';
        elements.chatTtsToggle.classList.add('active');
        elements.chatTtsToggle.title = 'Mute voice reading';
    } else {
        icon.className = 'fa-solid fa-volume-xmark';
        elements.chatTtsToggle.classList.remove('active');
        elements.chatTtsToggle.title = 'Enable voice reading';
    }
}

/**
 * Speak text using Web Speech API
 * @param {string} text - Text to speak
 */
function speakMessage(text) {
    if (!ttsEnabled || !('speechSynthesis' in window)) return;

    // Cancel any ongoing speech
    speechSynthesis.cancel();

    // Clean text (remove markdown/HTML, emojis for cleaner speech)
    const cleanText = text
        .replace(/\*\*/g, '')           // Remove bold markers
        .replace(/<[^>]*>/g, '')        // Remove HTML tags
        .replace(/•/g, ',')             // Replace bullets with pause
        .replace(/📋|📅|👤|📧|🎉|✓|✗/g, '')  // Remove emojis
        .trim();

    if (!cleanText) return;

    const utterance = new SpeechSynthesisUtterance(cleanText);

    // Set language based on current i18n language
    const lang = getCurrentLanguage();
    utterance.lang = lang === 'ar' ? 'ar-SA' : 'en-US';

    // Adjust speech settings
    utterance.rate = lang === 'ar' ? 0.9 : 1.0;  // Slightly slower for Arabic
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    // Find a suitable voice
    const voices = speechSynthesis.getVoices();
    const langPrefix = lang === 'ar' ? 'ar' : 'en';
    const preferredVoice = voices.find(v => v.lang.startsWith(langPrefix));
    if (preferredVoice) {
        utterance.voice = preferredVoice;
    }

    speechSynthesis.speak(utterance);
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', init);
