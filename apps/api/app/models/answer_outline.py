from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AnswerOutline(Base):
    __tablename__ = "answer_outlines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("questions.id"), nullable=False, unique=True, index=True)
    outline_text: Mapped[str] = mapped_column(Text, nullable=False)

    question = relationship("Question", back_populates="answer_outline")
