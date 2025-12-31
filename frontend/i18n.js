/**
 * ESAAL - Internationalization (i18n) System
 * Supports English (LTR) and Arabic (RTL)
 */

// Translation data
const translations = {
    en: {
        logo: {
            text: "ESAAL"
        },

        // Navigation
        nav: {
            services: "Services",
            howItWorks: "How It Works",
            about: "About",
            contact: "Contact",
            signIn: "Sign In",
            getStarted: "Get Started"
        },

        // Hero Section
        hero: {
            badge: "🌟 Trusted by 1M+ Users",
            title: "Expert Consultations",
            titleHighlight: "At Your Fingertips",
            description: "Connect with certified professionals in mental health, nutrition, family counseling, and wellness. Get personalized guidance through video, voice, or text consultations.",
            bookConsultation: "Book a Consultation",
            watchVideo: "Watch How It Works",
            stats: {
                experts: "Expert Consultants",
                consultations: "Consultations",
                rating: "User Rating"
            },
            card: {
                online: "● 50+ Online Now",
                title: "Ready to Help",
                description: "Our experts are available 24/7 for your consultation needs."
            }
        },

        // Services Section
        services: {
            badge: "Our Services",
            title: "Comprehensive Care for",
            titleHighlight: "Your Wellbeing",
            subtitle: "Choose from our wide range of consultation services tailored to your needs.",
            learnMore: "Learn More →",
            mentalHealth: {
                title: "Mental Health",
                description: "Connect with licensed therapists and counselors for depression, anxiety, stress management, and more."
            },
            nutrition: {
                title: "Nutrition",
                description: "Get personalized diet plans and nutritional advice from certified dietitians and nutritionists."
            },
            family: {
                title: "Family Counseling",
                description: "Navigate family challenges with expert guidance on parenting, relationships, and communication."
            },
            medical: {
                title: "Medical Consultation",
                description: "General medical advice and second opinions from qualified healthcare professionals."
            },
            wellness: {
                title: "Wellness Coaching",
                description: "Achieve your wellness goals with personalized coaching on lifestyle, fitness, and mindfulness."
            },
            support: {
                title: "24/7 Support",
                description: "Round-the-clock access to support services for urgent consultation needs."
            }
        },

        // How It Works Section
        howItWorks: {
            badge: "How It Works",
            title: "Start Your Journey in",
            titleHighlight: "3 Simple Steps",
            step1: {
                title: "Choose Your Service",
                description: "Browse our categories and select the type of consultation you need."
            },
            step2: {
                title: "Pick Your Expert",
                description: "View profiles, ratings, and specializations to find the perfect match."
            },
            step3: {
                title: "Start Consulting",
                description: "Connect via video, voice, or text at your preferred time."
            }
        },

        // Why Choose Us Section
        whyUs: {
            badge: "Why Choose ESAAL",
            title: "Your Trusted Partner for",
            titleHighlight: "Expert Care",
            features: {
                verified: {
                    title: "Verified Experts",
                    description: "All our consultants are certified and thoroughly vetted."
                },
                privacy: {
                    title: "Complete Privacy",
                    description: "Your consultations are confidential and secure."
                },
                scheduling: {
                    title: "Flexible Scheduling",
                    description: "Book appointments that fit your schedule, 24/7."
                },
                payment: {
                    title: "Multiple Payment Options",
                    description: "Pay securely with cards, digital wallets, or insurance."
                }
            },
            testimonial: {
                quote: "\"ESAAL helped me find the perfect therapist. The platform is easy to use and the consultations are professional.\"",
                author: "Sarah M.",
                role: "Mental Health Client"
            }
        },

        // CTA Section
        cta: {
            title: "Ready to Start Your Wellness Journey?",
            description: "Book your first consultation today and take the first step towards better wellbeing.",
            button: "Get Started Now"
        },

        // Footer
        footer: {
            tagline: "Connecting you with expert consultants for a healthier, happier life.",
            services: {
                title: "Services",
                medical: "Medical"
            },
            company: {
                title: "Company",
                about: "About Us",
                careers: "Careers",
                blog: "Blog",
                press: "Press"
            },
            support: {
                title: "Support",
                helpCenter: "Help Center",
                contact: "Contact Us",
                privacy: "Privacy Policy",
                terms: "Terms of Service"
            },
            copyright: "© 2024 ESAAL. All rights reserved."
        },

        // Chat Widget
        chat: {
            popup: "👋 Hi! Need help? I'm here to assist you with bookings and questions!",
            assistant: "ESAAL Assistant",
            placeholder: "Type your message...",
            welcome: "👋 Hello! Welcome to ESAAL.<br><br>I'm your virtual assistant. How can I help you today?",
            quickReplies: {
                bookAppointment: "📅 Book an appointment",
                learnServices: "ℹ️ Learn about services",
                talkToHuman: "💬 Talk to a human"
            },
            messages: {
                bookAppointment: "I want to book an appointment",
                learnServices: "What services do you offer?",
                talkToHuman: "I need to speak to a human agent"
            },
            errors: {
                connectionError: "I'm sorry, I'm having trouble connecting. Please try again.",
                connectionErrorLong: "I'm sorry, I'm having trouble connecting right now. Please try again in a moment."
            }
        }
    },

    ar: {
        logo: {
            text: "إسأل"
        },

        // Navigation
        nav: {
            services: "الخدمات",
            howItWorks: "كيف يعمل",
            about: "عن الشركة",
            contact: "اتصل بنا",
            signIn: "تسجيل الدخول",
            getStarted: "ابدأ الآن"
        },

        // Hero Section
        hero: {
            badge: "🌟 موثوق من أكثر من مليون مستخدم",
            title: "استشارات الخبراء",
            titleHighlight: "في متناول يديك",
            description: "تواصل مع محترفين معتمدين في الصحة النفسية والتغذية والاستشارات الأسرية والعافية. احصل على إرشادات شخصية عبر الفيديو أو الصوت أو الرسائل النصية.",
            bookConsultation: "احجز استشارة",
            watchVideo: "شاهد كيف يعمل",
            stats: {
                experts: "مستشار خبير",
                consultations: "استشارة",
                rating: "تقييم المستخدمين"
            },
            card: {
                online: "● +50 متصل الآن",
                title: "مستعدون للمساعدة",
                description: "خبراؤنا متاحون على مدار الساعة لتلبية احتياجاتك الاستشارية."
            }
        },

        // Services Section
        services: {
            badge: "خدماتنا",
            title: "رعاية شاملة من أجل",
            titleHighlight: "صحتك ورفاهيتك",
            subtitle: "اختر من مجموعة واسعة من خدمات الاستشارات المصممة لتلبية احتياجاتك.",
            learnMore: "اعرف المزيد ←",
            mentalHealth: {
                title: "الصحة النفسية",
                description: "تواصل مع معالجين ومستشارين مرخصين للاكتئاب والقلق وإدارة التوتر والمزيد."
            },
            nutrition: {
                title: "التغذية",
                description: "احصل على خطط غذائية مخصصة ونصائح غذائية من أخصائيي تغذية معتمدين."
            },
            family: {
                title: "الاستشارات الأسرية",
                description: "تجاوز تحديات الأسرة مع إرشادات خبراء حول الأبوة والعلاقات والتواصل."
            },
            medical: {
                title: "الاستشارات الطبية",
                description: "نصائح طبية عامة وآراء ثانية من متخصصين مؤهلين في الرعاية الصحية."
            },
            wellness: {
                title: "التدريب على العافية",
                description: "حقق أهدافك الصحية مع تدريب شخصي على نمط الحياة واللياقة والوعي الذهني."
            },
            support: {
                title: "دعم على مدار الساعة",
                description: "وصول على مدار الساعة لخدمات الدعم لاحتياجات الاستشارة العاجلة."
            }
        },

        // How It Works Section
        howItWorks: {
            badge: "كيف يعمل",
            title: "ابدأ رحلتك في",
            titleHighlight: "3 خطوات بسيطة",
            step1: {
                title: "اختر خدمتك",
                description: "تصفح فئاتنا واختر نوع الاستشارة التي تحتاجها."
            },
            step2: {
                title: "اختر خبيرك",
                description: "اطلع على الملفات الشخصية والتقييمات والتخصصات للعثور على المطابقة المثالية."
            },
            step3: {
                title: "ابدأ الاستشارة",
                description: "تواصل عبر الفيديو أو الصوت أو الرسائل النصية في الوقت الذي يناسبك."
            }
        },

        // Why Choose Us Section
        whyUs: {
            badge: "لماذا تختار إسأل",
            title: "شريكك الموثوق من أجل",
            titleHighlight: "رعاية الخبراء",
            features: {
                verified: {
                    title: "خبراء موثقون",
                    description: "جميع مستشارينا معتمدون وتم التحقق منهم بدقة."
                },
                privacy: {
                    title: "خصوصية كاملة",
                    description: "استشاراتك سرية وآمنة."
                },
                scheduling: {
                    title: "جدولة مرنة",
                    description: "احجز مواعيد تناسب جدولك على مدار الساعة."
                },
                payment: {
                    title: "خيارات دفع متعددة",
                    description: "ادفع بأمان ببطاقات الائتمان أو المحافظ الرقمية أو التأمين."
                }
            },
            testimonial: {
                quote: "\"ساعدتني إسأل في العثور على المعالج المثالي. المنصة سهلة الاستخدام والاستشارات احترافية.\"",
                author: "سارة م.",
                role: "عميلة صحة نفسية"
            }
        },

        // CTA Section
        cta: {
            title: "هل أنت مستعد لبدء رحلة العافية؟",
            description: "احجز استشارتك الأولى اليوم واتخذ الخطوة الأولى نحو رفاهية أفضل.",
            button: "ابدأ الآن"
        },

        // Footer
        footer: {
            tagline: "نربطك بمستشارين خبراء لحياة أكثر صحة وسعادة.",
            services: {
                title: "الخدمات",
                medical: "الطب"
            },
            company: {
                title: "الشركة",
                about: "من نحن",
                careers: "الوظائف",
                blog: "المدونة",
                press: "الصحافة"
            },
            support: {
                title: "الدعم",
                helpCenter: "مركز المساعدة",
                contact: "اتصل بنا",
                privacy: "سياسة الخصوصية",
                terms: "شروط الخدمة"
            },
            copyright: "© 2024 إسأل. جميع الحقوق محفوظة."
        },

        // Chat Widget
        chat: {
            popup: "👋 مرحباً! هل تحتاج مساعدة؟ أنا هنا لمساعدتك في الحجوزات والأسئلة!",
            assistant: "مساعد إسأل",
            placeholder: "اكتب رسالتك...",
            welcome: "👋 مرحباً! أهلاً بك في إسأل.<br><br>أنا مساعدك الافتراضي. كيف يمكنني مساعدتك اليوم؟",
            quickReplies: {
                bookAppointment: "📅 حجز موعد",
                learnServices: "ℹ️ تعرف على الخدمات",
                talkToHuman: "💬 التحدث مع شخص"
            },
            messages: {
                bookAppointment: "أريد حجز موعد",
                learnServices: "ما هي الخدمات التي تقدمونها؟",
                talkToHuman: "أحتاج للتحدث مع شخص حقيقي"
            },
            errors: {
                connectionError: "عذراً، أواجه مشكلة في الاتصال. يرجى المحاولة مرة أخرى.",
                connectionErrorLong: "عذراً، أواجه مشكلة في الاتصال حالياً. يرجى المحاولة مرة أخرى بعد قليل."
            }
        }
    }
};

// Current language state
let currentLanguage = 'en';

/**
 * Get nested translation value by key path
 * @param {Object} obj - Translation object
 * @param {string} path - Dot-separated key path
 * @returns {string} Translation value or path if not found
 */
function getNestedValue(obj, path) {
    return path.split('.').reduce((acc, part) => acc && acc[part], obj) || path;
}

/**
 * Update all translatable elements on the page
 */
function updatePageTranslations() {
    const lang = translations[currentLanguage];

    // Update text content for elements with data-i18n attribute
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.getAttribute('data-i18n');
        const translation = getNestedValue(lang, key);

        // Check if element has child elements we should preserve
        if (element.querySelector('[data-i18n]')) {
            // Only update direct text nodes
            const childNodes = Array.from(element.childNodes);
            childNodes.forEach(node => {
                if (node.nodeType === Node.TEXT_NODE && node.textContent.trim()) {
                    // This is a text node, update it
                    node.textContent = translation;
                }
            });
        } else {
            element.textContent = translation;
        }
    });

    // Update placeholders
    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.getAttribute('data-i18n-placeholder');
        const translation = getNestedValue(lang, key);
        element.placeholder = translation;
    });
}

/**
 * Set the document direction (LTR/RTL)
 * @param {string} lang - Language code
 */
function setDirection(lang) {
    const html = document.documentElement;

    if (lang === 'ar') {
        html.setAttribute('dir', 'rtl');
        html.setAttribute('lang', 'ar');
        document.body.classList.add('rtl');
        document.body.classList.remove('ltr');
    } else {
        html.setAttribute('dir', 'ltr');
        html.setAttribute('lang', 'en');
        document.body.classList.add('ltr');
        document.body.classList.remove('rtl');
    }
}

/**
 * Update language button states
 * @param {string} lang - Language code
 */
function updateLanguageButtons(lang) {
    document.querySelectorAll('.lang-btn').forEach(btn => {
        if (btn.getAttribute('data-lang') === lang) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

/**
 * Switch to a new language
 * @param {string} lang - Language code ('en' or 'ar')
 */
function switchLanguage(lang) {
    if (!translations[lang]) {
        console.error(`Language '${lang}' is not supported`);
        return;
    }

    currentLanguage = lang;

    // Save preference
    localStorage.setItem('esaal_language', lang);

    // Update direction
    setDirection(lang);

    // Update button states
    updateLanguageButtons(lang);

    // Update translations
    updatePageTranslations();

    // Update chat welcome message if it exists
    if (typeof window.updateWelcomeMessage === 'function') {
        window.updateWelcomeMessage();
    }

    console.log(`🌐 Language switched to: ${lang === 'ar' ? 'Arabic (RTL)' : 'English (LTR)'}`);
}

/**
 * Initialize the i18n system
 */
function initI18n() {
    // Check for saved language preference
    const savedLang = localStorage.getItem('esaal_language');

    // Detect browser language as fallback
    const browserLang = navigator.language.startsWith('ar') ? 'ar' : 'en';

    // Use saved preference, then browser language, then default to English
    const initialLang = savedLang || browserLang;

    // Set up language switcher click handlers
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const lang = btn.getAttribute('data-lang');
            switchLanguage(lang);
        });
    });

    // Apply initial language
    switchLanguage(initialLang);

    console.log('🌐 i18n system initialized');
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initI18n);

// Export for potential external use
window.i18n = {
    switchLanguage,
    getCurrentLanguage: () => currentLanguage,
    getTranslation: (key) => getNestedValue(translations[currentLanguage], key)
};
