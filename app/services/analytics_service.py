from __future__ import annotations

from collections import defaultdict
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.analytics import DailyIndexAnalytics, IndexDefinition


class AnalyticsService:
    @staticmethod
    def get_index_timeseries(db: Session, index_id: str, start_date: date, end_date: date) -> tuple[IndexDefinition | None, list[DailyIndexAnalytics]]:
        query = (
            select(IndexDefinition)
            .where(IndexDefinition.index_id == index_id)
            .options(selectinload(IndexDefinition.daily_analytics))
        )
        index_definition = db.scalar(query)
        if index_definition is None:
            return None, []

        filtered_rows = [
            row for row in index_definition.daily_analytics
            if start_date <= row.as_of_date <= end_date
        ]
        filtered_rows.sort(key=lambda row: row.as_of_date)
        return index_definition, filtered_rows

    @staticmethod
    def serialize_row(row: DailyIndexAnalytics) -> dict:
        return {
            'date': row.as_of_date.isoformat(),
            'total_return': round(row.total_return, 4),
            'sector_weightings': row.sector_weightings,
            'aggregated_esg_score': round(row.aggregated_esg_score, 2),
            'controversy_flags': row.controversy_flags,
        }

    @classmethod
    def build_portfolio_metrics(cls, rows: list[DailyIndexAnalytics]) -> dict:
        if not rows:
            return {
                'observations': 0,
                'period_return': 0.0,
                'average_esg_score': 0.0,
                'average_sector_allocation': {},
                'controversy_summary': {'days_with_flags': 0, 'flag_counts': {}},
            }

        sector_totals: dict[str, float] = defaultdict(float)
        controversy_counts: dict[str, int] = defaultdict(int)
        controversy_days = 0

        for row in rows:
            for sector, weight in row.sector_weightings.items():
                sector_totals[sector] += float(weight)
            if row.controversy_flags:
                controversy_days += 1
                for flag in row.controversy_flags:
                    controversy_counts[flag] += 1

        average_sector_allocation = {
            sector: round(total / len(rows), 4)
            for sector, total in sorted(sector_totals.items())
        }

        return {
            'observations': len(rows),
            'period_return': round(rows[-1].total_return - rows[0].total_return, 4),
            'average_esg_score': round(sum(row.aggregated_esg_score for row in rows) / len(rows), 2),
            'average_sector_allocation': average_sector_allocation,
            'controversy_summary': {
                'days_with_flags': controversy_days,
                'flag_counts': dict(sorted(controversy_counts.items())),
            },
        }