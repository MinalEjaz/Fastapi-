from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any


class AIProvider(ABC):
    """
    Abstract base class for AI providers
    All AI providers (Groq, OpenAI, etc.) must implement this interface
    """
    
    @abstractmethod
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate AI response
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model name to use (optional, uses default if not provided)
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens in response
            **kwargs: Additional provider-specific parameters
        
        Returns:
            Dictionary with:
                - content: Response text
                - model: Model used
                - usage: Token usage information
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if provider is available and working
        
        Returns:
            True if provider is healthy, False otherwise
        """
        pass





