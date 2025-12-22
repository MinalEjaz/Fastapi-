from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "facebook_users"
    
    username_id: str = Field(
        primary_key=True,
        index=True,
        description="Facebook User ID (PSID - Page-Scoped ID)"
    )
    username: Optional[str] = Field(
        default=None,
        index=True,
        description="Username or display name"
    )
    ai_enabled: bool = Field(
        default=True,
        index=True,
        description="Whether AI is enabled for this user"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="User creation timestamp"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        index=True,
        description="Last update timestamp"
    )

