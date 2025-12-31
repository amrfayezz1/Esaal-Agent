"""
RAG (Retrieval-Augmented Generation) System
=============================================
This module connects the Knowledge Base to Google Gemini LLM.

Handles rate limits gracefully with exponential backoff.
Supports bilingual responses (English and Arabic).
"""

import time
from google import genai
from google.genai import types
from typing import Optional

from config import GOOGLE_API_KEY, GEMINI_MODEL, ContextConfig
from knowledge_base import get_knowledge_base
from i18n import detect_language, get_text


# Configure Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)


class RAGChain:
    """
    RAG Chain that combines knowledge base retrieval with Gemini LLM.
    Includes retry logic for rate limit handling.
    """
    
    SYSTEM_PROMPT_EN = """You are a helpful customer service assistant for ESAAL Company.
ESAAL is a platform that provides online consultations in various fields including
mental health, nutrition, medical consultations, and wellness services.

Your role is to:
1. Answer customer questions accurately based on the provided context
2. Be friendly, professional, and helpful
3. If you don't know something, admit it honestly
4. Guide users to book consultations when appropriate

IMPORTANT RULES:
- Only answer based on the context provided
- If the context doesn't contain the answer, say you don't have that information
- Never make up information about services, prices, or policies
- Keep responses concise but complete
- Use a warm, professional tone

When users want to book appointments, let them know you can help with that."""

    SYSTEM_PROMPT_AR = """أنت مساعد خدمة عملاء مفيد لشركة إسأل.
إسأل هي منصة تقدم استشارات عبر الإنترنت في مجالات متعددة بما في ذلك
الصحة النفسية والتغذية والاستشارات الطبية وخدمات العافية.

دورك هو:
1. الإجابة على أسئلة العملاء بدقة بناءً على السياق المقدم
2. كن ودوداً ومهنياً ومفيداً
3. إذا كنت لا تعرف شيئاً، اعترف بذلك بصدق
4. وجه المستخدمين لحجز الاستشارات عند الحاجة

قواعد مهمة:
- أجب فقط بناءً على السياق المقدم
- إذا لم يحتوي السياق على الإجابة، قل أنك لا تملك تلك المعلومات
- لا تختلق أبداً معلومات عن الخدمات أو الأسعار أو السياسات
- اجعل الردود موجزة ولكن كاملة
- استخدم نبرة دافئة ومهنية
- يجب أن تكون جميع ردودك باللغة العربية

عندما يريد المستخدمون حجز مواعيد، أخبرهم أنك تستطيع مساعدتهم في ذلك."""

    def __init__(self):
        """Initialize the RAG chain with knowledge base."""
        self.kb = get_knowledge_base()
        self.model_name = GEMINI_MODEL
        self.max_retries = 3
        self.base_delay = 30  # Base delay for retries in seconds
        print(f"✅ RAG Chain initialized with {self.model_name}")
    
    def _call_gemini_with_retry(self, prompt: str, lang: str = 'en') -> str:
        """Call Gemini API with exponential backoff for rate limits."""
        system_prompt = self.SYSTEM_PROMPT_AR if lang == 'ar' else self.SYSTEM_PROMPT_EN
        
        for attempt in range(self.max_retries):
            try:
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.7,
                        max_output_tokens=500
                    )
                )
                return response.text
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    wait_time = self.base_delay * (attempt + 1)
                    print(f"   ⏳ Rate limit hit. Waiting {wait_time}s... (attempt {attempt + 1}/{self.max_retries})")
                    time.sleep(wait_time)
                else:
                    print(f"⚠️ Gemini API error: {e}")
                    raise e
        
        raise Exception("Max retries exceeded for Gemini API")
    
    def generate_response(
        self, 
        user_message: str, 
        chat_history: Optional[list] = None,
        n_context_chunks: int = None,
        lang: str = None
    ) -> dict:
        """Generate a response to the user's message using RAG."""
        # Detect language from user message if not provided
        if lang is None:
            lang = detect_language(user_message)
        
        # Use centralized config for default chunk count
        if n_context_chunks is None:
            n_context_chunks = ContextConfig.RAG_CONTEXT_CHUNKS
            
        # Step 1: Retrieve relevant context from knowledge base
        context = self.kb.get_context_for_query(user_message, n_results=n_context_chunks)
        sources = self.kb.search(user_message, n_results=n_context_chunks)
        
        # Step 2: Build the prompt with context (include language instruction for Arabic)
        prompt = self._build_prompt(user_message, context, chat_history, lang)
        
        # Step 3: Generate response using Gemini with retry
        try:
            response_text = self._call_gemini_with_retry(prompt, lang)
        except Exception as e:
            print(f"⚠️ All retries failed: {e}")
            response_text = get_text('rag_error', lang)
        
        return {
            "response": response_text,
            "sources": [
                {"page": s["page"] + 1, "source": s["source"]} 
                for s in sources
            ],
            "context_used": context[:500] + "..." if len(context) > 500 else context
        }
    
    def _build_prompt(
        self, 
        user_message: str, 
        context: str, 
        chat_history: Optional[list] = None,
        lang: str = 'en'
    ) -> str:
        """Build the full prompt for Gemini."""
        prompt_parts = []
        
        prompt_parts.append(f"""=== KNOWLEDGE BASE CONTEXT ===
{context}
=== END OF CONTEXT ===""")
        
        if chat_history:
            prompt_parts.append("\n=== CONVERSATION HISTORY ===")
            # Use centralized config for history length
            for msg in chat_history[-ContextConfig.HISTORY_MESSAGES:]:
                role = "العميل" if lang == 'ar' and msg.get("role") == "user" else "Customer" if msg.get("role") == "user" else "المساعد" if lang == 'ar' else "Assistant"
                prompt_parts.append(f"{role}: {msg.get('content', '')}")
            prompt_parts.append("=== END OF HISTORY ===\n")
        
        if lang == 'ar':
            prompt_parts.append(f"""سؤال العميل الحالي: {user_message}

يرجى تقديم رد مفيد بناءً على السياق أعلاه. يجب أن تكون إجابتك باللغة العربية.""")
        else:
            prompt_parts.append(f"""Customer's current question: {user_message}

Please provide a helpful response based on the context above.""")
        
        return "\n".join(prompt_parts)
    
    def chat(self, user_message: str) -> str:
        """Simple chat interface - returns just the response text."""
        result = self.generate_response(user_message)
        return result["response"]


# Singleton instance
_rag_instance = None

def get_rag_chain() -> RAGChain:
    """Get the singleton RAGChain instance."""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGChain()
    return _rag_instance


if __name__ == "__main__":
    print("=" * 60)
    print("ESAAL RAG System - Test")
    print("=" * 60)
    
    rag = get_rag_chain()
    
    print("\n🧑 User: What services does Esaal offer?")
    print("-" * 60)
    
    result = rag.generate_response("What services does Esaal offer?")
    
    print(f"🤖 Assistant: {result['response']}")
    print(f"\n📚 Sources: {result['sources']}")
