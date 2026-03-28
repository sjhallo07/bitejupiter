from __future__ import annotations

from datetime import datetime, UTC

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Table, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


company_theme_association = Table(
    'company_themes',
    Base.metadata,
    Column('company_id', ForeignKey('companies.id', ondelete='CASCADE'), primary_key=True),
    Column('theme_id', ForeignKey('themes.id', ondelete='CASCADE'), primary_key=True),
)


class Company(Base):
    __tablename__ = 'companies'
    __table_args__ = (UniqueConstraint('ticker', name='uq_companies_ticker'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    country: Mapped[str] = mapped_column(String(100), index=True)
    region: Mapped[str] = mapped_column(String(100), index=True)
    gics_sector: Mapped[str] = mapped_column(String(100), index=True)
    esg_score: Mapped[int] = mapped_column(Integer, index=True)
    pe_ratio: Mapped[float] = mapped_column()
    market_cap: Mapped[int] = mapped_column(BigInteger, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    themes: Mapped[list['Theme']] = relationship(
        secondary=company_theme_association,
        back_populates='companies',
        lazy='selectin',
    )


class Theme(Base):
    __tablename__ = 'themes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    companies: Mapped[list[Company]] = relationship(
        secondary=company_theme_association,
        back_populates='themes',
        lazy='selectin',
    )