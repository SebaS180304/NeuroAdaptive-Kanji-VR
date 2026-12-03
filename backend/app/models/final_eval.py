"""
Final evaluation (D-F6-377 (1)). DDL in alembic/versions/sql/0025_final_eval_up.sql.

Same item format as the kanji pre-test. kanji_id carries no reference: the
never-shown kanji are not in kanji_items.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, SmallInteger, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class FinalEvaluation(Base):
    __tablename__ = "final_evaluations"

    participant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True
    )
    modality: Mapped[str] = mapped_column(String(16), nullable=False)
    verbal_consent: Mapped[bool] = mapped_column(Boolean, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class FinalEvalResponse(Base):
    __tablename__ = "final_eval_responses"

    participant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("final_evaluations.participant_id", ondelete="CASCADE"), primary_key=True
    )
    kanji_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    kanji_char: Mapped[str] = mapped_column(String(4), nullable=False)
    studied: Mapped[bool] = mapped_column(Boolean, nullable=False)
    seq: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    self_report: Mapped[str] = mapped_column(String(8), nullable=False)
    typed_reading: Mapped[str | None] = mapped_column(String(64))
    typed_meaning: Mapped[str | None] = mapped_column(String(64))
    reading_correct_auto: Mapped[bool | None] = mapped_column(Boolean)
    meaning_correct_auto: Mapped[bool | None] = mapped_column(Boolean)
    reading_correct: Mapped[bool | None] = mapped_column(Boolean)
    meaning_correct: Mapped[bool | None] = mapped_column(Boolean)
    classification: Mapped[str] = mapped_column(String(16), nullable=False)
    answered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
