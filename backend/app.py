from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Generator

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from openai import OpenAI
from passlib.context import CryptContext
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlmodel import Session, SQLModel, create_engine, select

from backend.agents.memory import AdaptiveMemory, DeterministicEmbeddingProvider, OpenAIEmbeddingProvider
from backend.models import (
    ChatRequest,
    ChatResponse,
    ChatSession,
    FeedbackRequest,
    HealthResponse,
    Lead,
    LeadCreate,
    Message,
    PreferenceUpdate,
    TokenResponse,
    User,
    UserCreate,
    UserPreference,
)

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("adaptiva")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./adaptiva.db")
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALG = "HS256"
JWT_EXP_MINUTES = 60 * 24
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4.1-mini")

engine = create_engine(DATABASE_URL, echo=False)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="ADAPTIVA API", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
embedding_provider = OpenAIEmbeddingProvider(openai_client) if openai_client else DeterministicEmbeddingProvider()
memory = AdaptiveMemory(embedding_provider)


@app.on_event("startup")
def on_startup() -> None:
    SQLModel.metadata.create_all(engine)
    logger.info("ADAPTIVA backend started")


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return pwd_context.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXP_MINUTES)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        user_id = int(payload["sub"])
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def model_router(user: User, prompt: str) -> str:
    if user.plan == "enterprise" or len(prompt) > 1200:
        return os.getenv("ENTERPRISE_MODEL", "gpt-4.1")
    if "code" in prompt.lower() or "analyze" in prompt.lower():
        return os.getenv("ANALYSIS_MODEL", "gpt-4.1-mini")
    return DEFAULT_CHAT_MODEL


def call_llm(model: str, prompt: str, memory_context: list[str]) -> str:
    system_prompt = (
        "You are ADAPTIVA, an adaptive assistant. Use prior memory context when relevant.\n"
        f"Memory context: {memory_context}"
    )
    if openai_client:
        response = openai_client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content or ""

    return f"[Local mode] You said: {prompt[:300]}"


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", version=app.version, timestamp=datetime.utcnow())


@app.post("/auth/register", response_model=TokenResponse)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> TokenResponse:
    existing = db.exec(select(User).where(User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id))


@app.post("/auth/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> TokenResponse:
    user = db.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return TokenResponse(access_token=create_access_token(user.id))


@app.post("/chat", response_model=ChatResponse)
@limiter.limit("60/minute")
def chat(
    request: Request,
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatResponse:
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    if payload.chat_id:
        chat_session = db.get(ChatSession, payload.chat_id)
        if not chat_session or chat_session.user_id != user.id:
            raise HTTPException(status_code=404, detail="Chat not found")
    else:
        chat_session = ChatSession(user_id=user.id, title=payload.message[:48])
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)

    user_message = Message(chat_id=chat_session.id, role="user", content=payload.message)
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    context = memory.retrieve_context(db, user.id, payload.message, k=4)
    chosen_model = model_router(user, payload.message)
    reply_text = call_llm(chosen_model, payload.message, context)

    assistant_message = Message(
        chat_id=chat_session.id,
        role="assistant",
        content=reply_text,
        model_used=chosen_model,
        tokens_used=max(1, len(reply_text) // 4),
    )
    db.add(assistant_message)

    memory.store_memory(db, user.id, payload.message, source_message_id=user_message.id, importance=0.6)
    memory.store_memory(db, user.id, reply_text, source_message_id=assistant_message.id, importance=0.7)

    chat_session.updated_at = datetime.utcnow()
    db.add(chat_session)
    db.commit()

    return ChatResponse(
        chat_id=chat_session.id,
        reply=reply_text,
        model_used=chosen_model,
        memory_context=context,
    )


@app.get("/chats")
def list_chats(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[ChatSession]:
    return db.exec(select(ChatSession).where(ChatSession.user_id == user.id)).all()


@app.get("/chats/{chat_id}/messages")
def get_messages(chat_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[Message]:
    chat = db.get(ChatSession, chat_id)
    if not chat or chat.user_id != user.id:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db.exec(select(Message).where(Message.chat_id == chat_id)).all()


@app.post("/feedback")
def feedback(payload: FeedbackRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if payload.rating < 1 or payload.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be 1-5")

    message = db.get(Message, payload.message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    chat = db.get(ChatSession, message.chat_id)
    if not chat or chat.user_id != user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    message.rating = payload.rating
    db.add(message)
    db.commit()
    return {"ok": True}


@app.post("/preferences")
def update_preference(payload: PreferenceUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    existing = db.exec(
        select(UserPreference).where(UserPreference.user_id == user.id, UserPreference.key == payload.key)
    ).first()

    if existing:
        existing.value = payload.value
        existing.confidence = payload.confidence
        existing.updated_at = datetime.utcnow()
        db.add(existing)
    else:
        db.add(
            UserPreference(
                user_id=user.id,
                key=payload.key,
                value=payload.value,
                confidence=payload.confidence,
            )
        )

    db.commit()
    return {"ok": True}


@app.post("/marketing/leads")
@limiter.limit("20/minute")
def create_lead(request: Request, payload: LeadCreate, db: Session = Depends(get_db)) -> dict:
    existing = db.exec(select(Lead).where(Lead.email == payload.email)).first()
    if existing:
        return {"ok": True, "lead_id": existing.id, "stage": existing.stage}

    lead = Lead(email=payload.email, source=payload.source)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return {"ok": True, "lead_id": lead.id, "stage": lead.stage}
