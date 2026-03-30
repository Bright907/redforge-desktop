from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr
from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: EmailStr = Field(index=True, unique=True)
    hashed_password: str
    full_name: Optional[str] = None
    plan: str = Field(default="free", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chats: list[ChatSession] = Relationship(back_populates="user")
    preferences: list[UserPreference] = Relationship(back_populates="user")


class ChatSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    title: str = Field(default="New chat")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: Optional[User] = Relationship(back_populates="chats")
    messages: list[Message] = Relationship(back_populates="chat")


class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chat_id: int = Field(foreign_key="chatsession.id", index=True)
    role: str = Field(index=True)
    content: str
    tokens_used: int = 0
    model_used: str = "gpt-4.1-mini"
    rating: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chat: Optional[ChatSession] = Relationship(back_populates="messages")


class MemoryEmbedding(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    source_message_id: Optional[int] = Field(default=None, index=True)
    text: str
    embedding: str
    importance: float = 0.5
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserPreference(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    key: str = Field(index=True)
    value: str
    confidence: float = 0.5
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: Optional[User] = Relationship(back_populates="preferences")


class Lead(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: EmailStr = Field(index=True, unique=True)
    source: str = Field(default="organic")
    stage: str = Field(default="new", index=True)
    score: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ChatRequest(BaseModel):
    message: str
    chat_id: Optional[int] = None


class ChatResponse(BaseModel):
    chat_id: int
    reply: str
    model_used: str
    memory_context: list[str]


class FeedbackRequest(BaseModel):
    message_id: int
    rating: int


class PreferenceUpdate(BaseModel):
    key: str
    value: str
    confidence: float = 0.7


class LeadCreate(BaseModel):
    email: EmailStr
    source: str = "organic"


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
