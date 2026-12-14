from sqlalchemy import CheckConstraint, BigInteger, String, Integer, UniqueConstraint, DateTime, text, func, Text, Index, ForeignKey
from sqlalchemy.orm import  Mapped, mapped_column
from datetime import datetime
from app.db.base import Base


class Invitations(Base):

    __tablename__ = "invitations"

    __table_args__ = (
        UniqueConstraint("token_hash", name="token_hash"),
        CheckConstraint("role IN ('hr', 'recruiter')", name="invitation_roll_allowed"),
        Index(
            "uq_invitation_open_email",
            "company_id",
            text("lower(email)"),
            unique=True,
            postgresql_where=text(
                "accepted_at IS NULL AND revoked_at IS NULL AND deleted_at IS NULL"
            ),
        )
    )

    id: Mapped[int]=mapped_column(BigInteger,primary_key=True)
    company_id:Mapped[int]=mapped_column(BigInteger, ForeignKey("companies.id"), nullable=False, index=True)
    email:Mapped[str]=mapped_column(String(255))
    role:Mapped[str]=mapped_column(String(20))
    token_hash:Mapped[str]=mapped_column(String(255))
    invited_by_user_id:Mapped[int]=mapped_column(BigInteger,ForeignKey("users.id"), nullable=False,)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    accepted_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True), nullable=True)
    