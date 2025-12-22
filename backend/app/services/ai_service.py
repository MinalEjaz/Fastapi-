from typing import List, Dict, Optional, Any, Union
import json
import logging
from database.models.facebook.thread import Thread as FacebookThread
from database.models.whatsapp.thread import Thread as WhatsAppThread
from database.models.instagram.thread import Thread as InstagramThread
from app.services.providers.groq_provider import GroqProvider
from app.config.ai_config import get_ai_config

logger = logging.getLogger(__name__)

# Type alias for thread types
ThreadType = Union[FacebookThread, WhatsAppThread, InstagramThread]


class AIService:
    """
    AI Service for orchestrating AI response generation
    Handles context building, provider selection, and error handling
    """
    
    def __init__(self):
        """Initialize AI service with providers"""
        self.config = get_ai_config()
        
        # Initialize Groq provider (required)
        self.groq_provider = GroqProvider(
            api_key=self.config.groq_api_key,
            default_model=self.config.groq_model,
            base_url=self.config.groq_base_url,
        )
        
        # Groq-only mode (OpenAI removed)
        self.openai_provider = None
        logger.info("OpenAI removed; running Groq-only mode")
    
    def build_conversation_context(
        self,
        thread: ThreadType,
        max_messages: Optional[int] = None
    ) -> List[Dict[str, str]]:
        """
        Build conversation context from thread history
        
        Args:
            thread: Thread object (FacebookThread, WhatsAppThread, or InstagramThread) with messages
            max_messages: Maximum number of messages to include (defaults to config)
        
        Returns:
            List of message dictionaries formatted for AI provider
        """
        max_messages = max_messages or self.config.max_context_messages
        
        # Parse messages from thread
        messages = json.loads(thread.messages) if thread.messages else []
        
        # Get last N messages
        recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages
        
        # Build formatted messages for AI
        formatted_messages = []
        
        # Add system prompt first
        formatted_messages.append({
            "role": "system",
            "content": self.config.system_prompt
        })
        
        # Add conversation history
        for msg in recent_messages:
            # Map role: "user" or "assistant" (both supported by AI providers)
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if content:  # Only add non-empty messages
                formatted_messages.append({
                    "role": role,
                    "content": content
                })
        
        logger.info(f"Built context with {len(formatted_messages)} messages (including system prompt)")
        return formatted_messages
    
    async def generate_response(
        self,
        thread: ThreadType,
        user_message: Optional[str] = None
    ) -> Optional[str]:
        """
        Generate AI response for a conversation thread
        
        Args:
            thread: Thread object (FacebookThread, WhatsAppThread, or InstagramThread) with conversation history
            user_message: Optional new user message (if not already in thread)
        
        Returns:
            AI-generated response text, or None if generation fails
        """
        try:
            # Build conversation context
            messages = self.build_conversation_context(thread)
            
            # Add new user message if provided (and not already in thread)
            if user_message:
                messages.append({
                    "role": "user",
                    "content": user_message
                })
            
            logger.info(
                "AI generation request",
                extra={
                    "provider": "groq",
                    "model": self.config.groq_model,
                    "temperature": self.config.temperature,
                    "max_tokens": self.config.max_tokens,
                    "message_count": len(messages),
                    "has_user_message": user_message is not None,
                },
            )
            
            # Try primary provider (Groq)
            try:
                logger.info(f"Attempting to generate response with Groq (model: {self.config.groq_model})")
                response = await self.groq_provider.generate_response(
                    messages=messages,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )
                
                ai_response = response.get("content", "").strip()
                
                if ai_response:
                    logger.info(
                        "Successfully generated response with Groq",
                        extra={
                            "chars": len(ai_response),
                            "model": response.get("model"),
                            "usage": response.get("usage"),
                        },
                    )
                    return ai_response
                else:
                    raise ValueError("Empty response from Groq")
                    
            except Exception as groq_error:
                logger.error(
                    "Groq provider failed",
                    extra={
                        "error": str(groq_error),
                        "model": self.config.groq_model,
                    },
                    exc_info=True,
                )
                # No fallback; Groq-only
                return None
                    
        except Exception as e:
            logger.error("Error generating AI response", extra={"error": str(e)}, exc_info=True)
            return None
    
    async def health_check(self) -> Dict[str, bool]:
        """
        Check health of all AI providers
        
        Returns:
            Dictionary with provider health status
        """
        health_status = {
            "groq": await self.groq_provider.health_check()
        }
        
        return health_status


# Global AI service instance (singleton)
_ai_service: Optional[AIService] = None


def get_ai_service() -> AIService:
    """
    Get AI service instance (singleton pattern)
    
    Returns:
        AIService instance
    """
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service
