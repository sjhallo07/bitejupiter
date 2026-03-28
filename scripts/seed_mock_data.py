from datetime import UTC, date, datetime, timedelta
import random
import json
import sys
from pathlib import Path

from faker import Faker

try:
    import pandas as pd
except ImportError:  # pragma: no cover - optional convenience dependency
    pd = None

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.init_db import create_all_tables
from app.db.session import SessionLocal
from app.models.analytics import DailyIndexAnalytics, IndexDefinition
from app.models.universe import Company, Theme

fake = Faker()

REGION_COUNTRY_MAP = {
    'North America': ['United States', 'Canada', 'Mexico'],
    'Europe': ['United Kingdom', 'Germany', 'France', 'Netherlands', 'Spain'],
    'Asia Pacific': ['Japan', 'Australia', 'Singapore', 'South Korea', 'India'],
    'Latin America': ['Brazil', 'Chile', 'Colombia'],
}
SECTORS = ['Technology', 'Financials', 'Healthcare', 'Industrials', 'Energy', 'Consumer Discretionary']
THEMES = ['Clean Energy', 'AI', 'Cybersecurity', 'Water Security', 'Robotics', 'Cloud Computing', 'Digital Health']
INDEX_DEFINITIONS = [
    ('GWAT', 'Global Water Index', 'Global water infrastructure and desalination leaders'),
    ('CLEN', 'Clean Energy Leaders Index', 'Companies with high exposure to clean energy transition themes'),
]
CONTROVERSY_POOL = ['Environmental Incident', 'Labor Dispute', 'Governance Probe', 'Supply Chain Alert']


def _build_ticker(existing: set[str]) -> str:
    while True:
        ticker = fake.unique.lexify(text='????').upper()
        if ticker not in existing:
            existing.add(ticker)
            return ticker


def generate_company_seed(rows: int = 10):
    records = []
    used_tickers: set[str] = set()
    for _ in range(rows):
        region = random.choice(list(REGION_COUNTRY_MAP.keys()))
        country = random.choice(REGION_COUNTRY_MAP[region])
        sector = random.choice(SECTORS)
        themes = sorted(random.sample(THEMES, k=random.randint(1, 3)))
        records.append(
            {
                'ticker': _build_ticker(used_tickers),
                'name': fake.company(),
                'country': country,
                'region': region,
                'gics_sector': sector,
                'esg_score': fake.random_int(min=35, max=95),
                'pe_ratio': round(random.uniform(5.0, 42.0), 2),
                'market_cap': fake.random_int(min=750_000_000, max=850_000_000_000),
                'themes': themes,
                'created_at': datetime.now(UTC).isoformat(),
            }
        )
    if pd is not None:
        return pd.DataFrame(records)
    return records


def seed_database(rows: int = 500) -> int:
    create_all_tables()
    dataset = generate_company_seed(rows)
    records = dataset.to_dict(orient='records') if pd is not None else dataset

    with SessionLocal() as session:
        session.query(Company).delete()
        session.query(Theme).delete()
        session.commit()

        theme_map = {name: Theme(name=name) for name in THEMES}
        session.add_all(theme_map.values())
        session.flush()

        companies = []
        for record in records:
            companies.append(
                Company(
                    ticker=record['ticker'],
                    name=record['name'],
                    country=record['country'],
                    region=record['region'],
                    gics_sector=record['gics_sector'],
                    esg_score=record['esg_score'],
                    pe_ratio=record['pe_ratio'],
                    market_cap=record['market_cap'],
                    created_at=datetime.now(UTC),
                    themes=[theme_map[theme_name] for theme_name in record['themes']],
                )
            )

        session.add_all(companies)
        session.commit()
        return len(companies)


def _random_sector_weights() -> dict[str, float]:
    chosen = random.sample(SECTORS, k=4)
    raw_weights = [random.uniform(0.05, 0.45) for _ in chosen]
    total = sum(raw_weights)
    normalized = [weight / total for weight in raw_weights]
    return {sector: round(weight, 4) for sector, weight in zip(chosen, normalized)}


def _generate_analytics_rows(index_definition: IndexDefinition, trading_days: list[date]) -> list[DailyIndexAnalytics]:
    cumulative_return = random.uniform(-0.08, 0.06)
    rows: list[DailyIndexAnalytics] = []

    for trading_day in trading_days:
        cumulative_return += random.uniform(-0.012, 0.014)
        controversy_flags = random.sample(CONTROVERSY_POOL, k=random.choice([0, 0, 0, 1, 1, 2]))
        rows.append(
            DailyIndexAnalytics(
                index_definition=index_definition,
                as_of_date=trading_day,
                total_return=round(cumulative_return, 4),
                sector_weightings=_random_sector_weights(),
                aggregated_esg_score=round(random.uniform(58.0, 86.0), 2),
                controversy_flags=controversy_flags,
                created_at=datetime.now(UTC),
            )
        )
    return rows


def seed_analytics_database() -> int:
    create_all_tables()
    trading_days = [date.today() - timedelta(days=offset) for offset in range(365) if (date.today() - timedelta(days=offset)).weekday() < 5]
    trading_days.sort()

    with SessionLocal() as session:
        session.query(DailyIndexAnalytics).delete()
        session.query(IndexDefinition).delete()
        session.commit()

        index_objects = [IndexDefinition(index_id=index_id, name=name, description=description) for index_id, name, description in INDEX_DEFINITIONS]
        session.add_all(index_objects)
        session.flush()

        total_rows = 0
        for index_object in index_objects:
            rows = _generate_analytics_rows(index_object, trading_days)
            session.add_all(rows)
            total_rows += len(rows)

        session.commit()
        return total_rows


if __name__ == '__main__':
    inserted = seed_database(500)
    analytics_rows = seed_analytics_database()
    df = generate_company_seed(10)
    print(f'Seeded {inserted} companies into the database.')
    print(f'Seeded {analytics_rows} daily analytics rows across 2 indexes into the database.')
    if pd is not None:
        print(df.head().to_string(index=False))
    else:
        print(json.dumps(df[:3], indent=2))
