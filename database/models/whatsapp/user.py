from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "whatsapp_users"
    
    wa_id: str = Field(
        primary_key=True,
        index=True,
        description="WhatsApp ID (e.g., 919876543210@c.us or phone number)"
    )
    number: Optional[str] = Field(
        default=None,
        index=True,
        description="Phone number"
    )
   
    username: Optional[str] = Field(
        default=None,
        index=True,
        description="Username"
    )
    ai_enabled: bool = Field(
        default=False,
        index=True,
        description="Whether AI is enabled for this user"
    )
