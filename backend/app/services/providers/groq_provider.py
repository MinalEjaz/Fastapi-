from openai import OpenAI
from typing import List, Dict, Optional, Any
import asyncio
import logging
from .base import AIProvider

logger = logging.getLogger(__name__)


class GroqProvider(AIProvider):
    """
    Groq provider using OpenAI SDK
    Groq supports OpenAI-compatible API endpoint
    """
    
    def __init__(
        self,
        api_key: str,
        default_model: str = "llama-3.1-70b-versatile",
        base_url: str = "https://api.groq.com/openai/v1",
    ):
        """
        Initialize Groq provider
        
        Args:
            api_key: Groq API key
            default_model: Default model to use (e.g., "llama-3.1-70b-versatile")
            base_url: Groq API base URL (OpenAI-compatible)
        """
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.default_model = default_model
        self.base_url = base_url
    
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate AI response using Groq with Llama models
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model name (defaults to self.default_model)
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens in response
            **kwargs: Additional parameters
        
        Returns:
            Dictionary with content, model, and usage information
        """
        selected_model = model or self.default_model
        logger.info(
            "GroqProvider generate_response start",
            extra={
                "model": selected_model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "message_count": len(messages),
            },
        )

        try:
            # Run synchronous OpenAI call in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=selected_model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs,
                ),
            )

            result = {
                "content": response.choices[0].message.content,
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                },
            }

            logger.info(
                "GroqProvider generate_response success",
                extra={
                    "model": result["model"],
                    "usage": result["usage"],
                    "content_chars": len(result["content"] or ""),
                },
            )

            return result
        except Exception as e:
            logger.error(
                "GroqProvider generate_response failed",
                extra={
                    "model": selected_model,
                    "error": str(e),
                },
                exc_info=True,
            )
            raise
    
    async def health_check(self) -> bool:
        """
        Check if Groq API is available
        
        Returns:
            True if API is accessible, False otherwise
        """
        try:
            # Simple test request
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=self.default_model,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5
                )
            )
            return True
        except Exception:
            return False



