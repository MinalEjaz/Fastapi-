from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid

class MessageRole(str, Enum):
    """Message sender role"""
    USER = "user"
    AI = "AI"
    ADMIN = "admin"

class Message(SQLModel, table=True):
    """
    Facebook Message table (equivalent to Twilio_message)
    Stores individual messages with role, user reference, and timestamps
    """
    __tablename__ = "facebook_messages"
    
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        index=True,
        description="Unique message identifier (UUID)"
    )
    message: str = Field(
        description="Message content/body"
    )
    role: MessageRole = Field(
        index=True,
        description="Message sender role (user, AI, or admin)"
    )
    user_id: str = Field(
        index=True,
        foreign_key="facebook_users.username_id",
        description="Foreign key to facebook_users.username_id"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="Message creation timestamp (combines day and time)"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="Last update timestamp"
    )
