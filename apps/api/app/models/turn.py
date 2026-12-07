"""Single user/coach turn inside a session."""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Turn(Base):
    __tablename__ = "turns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("sessions.id", ondelete="CASCADE"), index=True
    )
    user_text: Mapped[str] = mapped_column(Text)
    coach_reply: Mapped[str] = mapped_column(Text)
    top_fix: Mapped[str] = mapped_column(Text)
    better_version: Mapped[str] = mapped_column(Text)
    score_clarity: Mapped[int] = mapped_column(Integer)
    score_structure: Mapped[int] = mapped_column(Integer)
    score_brevity: Mapped[int] = mapped_column(Integer)
    score_confidence: Mapped[int] = mapped_column(Integer)
    fillers: Mapped[list] = mapped_column(JSON, default=list)
    patterns: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session = relationship("PracticeSession", back_populates="turns")
