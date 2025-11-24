from sqlmodel import SQLModel, Field
from typing import Optional
from enum import Enum
import uuid

class Role(str,Enum):
    ADMIN="admin"
    USER="user"

class User(SQLModel, table=True):
    """Application user (admin or regular)."""

    __tablename__ = "users"

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        description="Primary key UUID stored as string",
    )
    name: str = Field(index=True, description="Full name")
    email: str = Field(index=True, unique=True, description="Email address")
    password_hash: str = Field(description="BCrypt hashed password")
    role: Role = Field(
        index=True,
        default=Role.USER,
        description="Role of the user (admin or user)",
    )