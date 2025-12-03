from sqlmodel import SQLModel, Field, Column, JSON
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import json

class Thread(SQLModel, table=True):
    __tablename__ = "instagram_threads"
    
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        index=True,
        description="Unique thread identifier"
    )
    user_id: str = Field(
        index=True,
        description="User ID (Foreign key to instagram_users.username_id)"
    )
    messages: str = Field(
        default="[]",
        description="Messages array as JSON string. Each message has: content, role (user/assistant), isAIGenerated, timestamp"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="Thread creation timestamp"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="Last update timestamp"
    )

