from sqlalchemy import BigInteger, String, Integer, CheckConstraint, Index, UniqueConstraint, DateTime, text, func, ForeignKey
from sqlalchemy.orm import  Mapped, mapped_column
from datetime import datetime
from app.db.base import Base


class Users(Base):

    __tablename__ = "users"

    __table_args__ = (
        UniqueConstraint("email", name="user_email"),
        CheckConstraint("email = lower(email)", name="user_email_check"),
        CheckConstraint("role IN ('hr', 'recruiter', 'admin')", name="users_role_allowed"),
        CheckConstraint("is_active IN (0, 1)", name="users_is_active_01"),
        Index("users_role_is_active", "role", "is_active")
    )

    id: Mapped[int]=mapped_column(BigInteger,primary_key=True)
    company_id:Mapped[int]=mapped_column(BigInteger, ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False, index=True)
    email:Mapped[str]=mapped_column(String(255))
    password_hash:Mapped[str]=mapped_column(String(255))
    first_name:Mapped[str]=mapped_column(String(100))
    last_name:Mapped[str]=mapped_column(String(100))
    phone:Mapped[str|None]=mapped_column(String(30))
    role:Mapped[str]=mapped_column(String(20))
    is_active:Mapped[int]=mapped_column(Integer, nullable=False, default=1, server_default=text("1"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True), nullable=True)
    