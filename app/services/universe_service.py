from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, selectinload

from app.models.universe import Company, Theme
from app.schemas.tool_requests import UniverseFilterRequest


class UniverseService:
    @staticmethod
    def _base_query() -> Select[tuple[Company]]:
        return select(Company).options(selectinload(Company.themes)).order_by(Company.ticker)

    @classmethod
    def filter_companies(cls, db: Session, filters: UniverseFilterRequest) -> list[Company]:
        query = cls._base_query()

        if filters.regions:
            query = query.where(Company.region.in_(filters.regions))
        if filters.countries:
            query = query.where(Company.country.in_(filters.countries))
        if filters.sectors:
            query = query.where(Company.gics_sector.in_(filters.sectors))
        if filters.min_esg_score is not None:
            query = query.where(Company.esg_score >= filters.min_esg_score)
        if filters.min_pe_ratio is not None:
            query = query.where(Company.pe_ratio >= filters.min_pe_ratio)
        if filters.max_pe_ratio is not None:
            query = query.where(Company.pe_ratio <= filters.max_pe_ratio)
        if filters.min_market_cap is not None:
            query = query.where(Company.market_cap >= filters.min_market_cap)
        if filters.max_market_cap is not None:
            query = query.where(Company.market_cap <= filters.max_market_cap)
        if filters.themes:
            query = query.join(Company.themes).where(Theme.name.in_(filters.themes)).distinct()

        return list(db.scalars(query).all())

    @staticmethod
    def serialize_company(company: Company) -> dict:
        return {
            'ticker': company.ticker,
            'name': company.name,
            'country': company.country,
            'region': company.region,
            'gics_sector': company.gics_sector,
            'esg_score': company.esg_score,
            'pe_ratio': round(company.pe_ratio, 2),
            'market_cap': company.market_cap,
            'themes': sorted(theme.name for theme in company.themes),
        }