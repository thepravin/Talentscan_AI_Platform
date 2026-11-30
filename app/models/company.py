from sqlalchemy import CheckConstraint, BigInteger, String, Integer, UniqueConstraint, DateTime, text, func, Text, Index
from sqlalchemy.orm import  Mapped, mapped_column
from datetime import datetime
from app.db.base import Base


class Companies(Base):

    __tablename__ = "companies"

    __table_args__ = (
        UniqueConstraint("slug", name="company_slug"),
        Index("company_is_active", "is_active"),
        CheckConstraint("is_active IN (0, 1)", name="company_is_active_01"),
    )

    id: Mapped[int]=mapped_column(BigInteger,primary_key=True)
    name:Mapped[str]=mapped_column(String(255))
    slug:Mapped[str]=mapped_column(String(255))
    website:Mapped[str|None]=mapped_column(String(255))
    logo_url:Mapped[str|None]=mapped_column(String(500))
    description:Mapped[str|None]=mapped_column(Text)
    industry:Mapped[str|None]=mapped_column(String(100))
    founded_year:Mapped[int|None]=mapped_column(Integer)
    size_range:Mapped[str|None]=mapped_column(String(50))
    is_active:Mapped[int]=mapped_column(Integer, nullable=False, default=1, server_default=text("1"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime|None] = mapped_column(DateTime(timezone=True), nullable=True)
    