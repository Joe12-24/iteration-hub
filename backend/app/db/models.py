from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class BadcaseCase(Base):
    __tablename__ = "badcase_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    external_key: Mapped[str] = mapped_column(String(128), unique=True, index=True)

    source_type: Mapped[str] = mapped_column(String(32), default="diss", index=True)
    status: Mapped[str] = mapped_column(String(64), default="pending_gaoju", index=True)
    assignee: Mapped[str] = mapped_column(String(64), default="gaoju", index=True)
    root_cause: Mapped[str | None] = mapped_column(String(64), nullable=True)
    domain: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)

    domain_field: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ask_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    diss_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    analysis_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    fix_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    faq_draft: Mapped[str | None] = mapped_column(Text, nullable=True)
    workflow_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    request_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    conversation_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    chat_link: Mapped[str | None] = mapped_column(String(512), nullable=True)
    raw_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_payload: Mapped[str | None] = mapped_column(Text, nullable=True)

    batch_passed: Mapped[bool | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    transitions: Mapped[list["CaseTransition"]] = relationship(
        back_populates="case",
        order_by="CaseTransition.created_at.desc()",
        cascade="all, delete-orphan",
    )


class CaseTransition(Base):
    __tablename__ = "case_transitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("badcase_cases.id", ondelete="CASCADE"), index=True)

    action: Mapped[str] = mapped_column(String(64))
    from_status: Mapped[str] = mapped_column(String(64))
    to_status: Mapped[str] = mapped_column(String(64))
    from_assignee: Mapped[str | None] = mapped_column(String(64), nullable=True)
    to_assignee: Mapped[str | None] = mapped_column(String(64), nullable=True)
    operator: Mapped[str] = mapped_column(String(64))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    case: Mapped[BadcaseCase] = relationship(back_populates="transitions")
