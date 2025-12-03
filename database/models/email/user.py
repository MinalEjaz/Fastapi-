from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "email_users"
    
    email_id: str = Field(
        primary_key=True,
        index=True,
        description="Email ID (email address as primary key)"
    )
    email: str = Field(
        index=True,
        unique=True,
        description="Email address"
    )
    ai_enabled: bool = Field(
        default=False,
        index=True,
        description="Whether AI is enabled for this user"
    )

