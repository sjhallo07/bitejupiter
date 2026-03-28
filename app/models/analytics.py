from __future__ import annotations

from datetime import date, datetime, UTC

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class IndexDefinition(Base):
    __tablename__ = 'index_definitions'
    __table_args__ = (UniqueConstraint('index_id', name='uq_index_definitions_index_id'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    index_id: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(String(500), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    daily_analytics: Mapped[list['DailyIndexAnalytics']] = relationship(
        back_populates='index_definition',
        cascade='all, delete-orphan',

    )


class DailyIndexAnalytics(Base):
    __tablename__ = 'daily_index_analytics'
    __table_args__ = (UniqueConstraint('index_definition_id', 'as_of_date', name='uq_index_daily_date'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    index_definition_id: Mapped[int] = mapped_column(ForeignKey('index_definitions.id', ondelete='CASCADE'), index=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    total_return: Mapped[float] = mapped_column(Float)
    sector_weightings: Mapped[dict] = mapped_column(JSON)
    aggregated_esg_score: Mapped[float] = mapped_column(Float)
    controversy_flags: Mapped[list[str]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    index_definition: Mapped[IndexDefinition] = relationship(back_populates='daily_analytics')