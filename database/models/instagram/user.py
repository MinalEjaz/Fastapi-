from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "instagram_users"
    
    username_id: str = Field(
        primary_key=True,
        index=True,
        description="Username ID (username as primary key)"
    )
    username: str = Field(
        index=True,
        unique=True,
        description="Username"
    )
    ai_enabled: bool = Field(
        default=False,
        index=True,
        description="Whether AI is enabled for this user"
    )

