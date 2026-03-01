from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CheckInQuestion(Base):
    __tablename__ = "checkin_questions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), default="general", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)


class UserCheckIn(Base):
    __tablename__ = "user_checkins"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, index=True)
    responses: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    detected_themes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    user = relationship("User", back_populates="checkins")
    recommendation_logs = relationship("RecommendationLog", back_populates="checkin", cascade="all,delete-orphan")

