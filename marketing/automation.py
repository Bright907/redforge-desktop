"""Simple autonomous marketing worker for ADAPTIVA.
Run with: python marketing/automation.py
"""

import os
import smtplib
import time
from email.message import EmailMessage

from sqlmodel import Session, create_engine, select

from backend.models import Lead

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./adaptiva.db")
SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
SENDER = os.getenv("MARKETING_SENDER", "hello@adaptiva.ai")

engine = create_engine(DATABASE_URL)


def send_email(to_email: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"] = SENDER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.send_message(msg)


def run_once() -> int:
    sent = 0
    with Session(engine) as db:
        leads = db.exec(select(Lead).where(Lead.stage == "new")).all()
        for lead in leads:
            send_email(
                lead.email,
                "Welcome to ADAPTIVA",
                "Day 1: Your adaptive AI workspace is ready. Upgrade to Pro for collaboration + analytics.",
            )
            lead.stage = "nurture_day_1"
            db.add(lead)
            sent += 1
        db.commit()
    return sent


if __name__ == "__main__":
    while True:
        delivered = run_once()
        print(f"sent={delivered}")
        time.sleep(3600)
