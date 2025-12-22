from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class AIConfig(BaseSettings):
    """
    AI Configuration settings
    Loads from environment variables (.env file)
    """
    
    # Pydantic v2 configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"  # Ignore extra environment variables not defined in AIConfig
    )
    
    # Groq settings
    groq_api_key: str
    groq_model: Optional[str] = None  # Can be set via GROQ_MODEL
    groq_default_model: Optional[str] = None  # Can be set via GROQ_DEFAULT_MODEL
    groq_base_url: str = "https://api.groq.com/openai/v1"
    
    # General settings
    default_provider: str = "groq"  # Use Groq as primary
    max_context_messages: int = 10  # Number of previous messages to include
    max_tokens: int = 500  # Maximum tokens in AI response
    temperature: float = 0.7  # Sampling temperature (0.0 to 2.0)
    timeout: float = 5.0  # Request timeout in seconds
    
    # System prompt
    system_prompt: str = "You are a helpful customer support assistant. Be friendly, concise, and helpful."
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Support both GROQ_MODEL and GROQ_DEFAULT_MODEL
        # Updated default model (llama-3.1-70b-versatile was decommissioned)
        if not self.groq_model:
            self.groq_model = self.groq_default_model or "llama-3.3-70b-versatile"


# Global config instance (will be initialized when needed)
_ai_config: Optional[AIConfig] = None


def get_ai_config() -> AIConfig:
    """
    Get AI configuration instance (singleton pattern)
    
    Returns:
        AIConfig instance
    """
    global _ai_config
    if _ai_config is None:
        _ai_config = AIConfig()
    return _ai_config
