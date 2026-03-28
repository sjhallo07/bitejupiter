from pathlib import Path
from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.models.analytics import DailyIndexAnalytics, IndexDefinition
from app.models.universe import Company, Theme

client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get('/health')
    assert response.status_code == 200
    payload = response.json()
    assert payload['status'] == 'ok'


def test_assistant_config_exposes_prompt_and_tools() -> None:
    response = client.get('/api/assistant/config')
    assert response.status_code == 200
    payload = response.json()
    assert 'system_prompt' in payload
    assert 'tool_definitions' in payload
    assert any(tool['name'] == 'query_rag_knowledge_base' for tool in payload['tool_definitions'])


def test_rag_query_endpoint() -> None:
    response = client.post(
        '/api/rag/query',
        json={'search_query': 'Clean Energy weighting methodology', 'document_type': 'methodology'},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload['service'] == 'rag_knowledge_base'


def test_reference_data_lookup_endpoint() -> None:
    response = client.post('/api/refdata/lookup', json={'query': 'AAPL'})
    assert response.status_code == 200
    payload = response.json()
    assert payload['query'] == 'AAPL'


def test_universe_filter_returns_matching_assets(tmp_path: Path) -> None:
    db_path = tmp_path / 'universe_test.db'
    engine = create_engine(f'sqlite:///{db_path}')
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as session:
        clean_energy = Theme(name='Clean Energy')
        ai_theme = Theme(name='AI')
        session.add_all([clean_energy, ai_theme])
        session.flush()

        session.add_all(
            [
                Company(
                    ticker='TECH',
                    name='Tech Clean Corp',
                    country='United States',
                    region='North America',
                    gics_sector='Technology',
                    esg_score=88,
                    pe_ratio=18.5,
                    market_cap=250_000_000_000,
                    themes=[clean_energy, ai_theme],
                ),
                Company(
                    ticker='BANK',
                    name='Bank Legacy Plc',
                    country='United Kingdom',
                    region='Europe',
                    gics_sector='Financials',
                    esg_score=61,
                    pe_ratio=9.2,
                    market_cap=90_000_000_000,
                    themes=[ai_theme],
                ),
            ]
        )
        session.commit()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.post(
            '/api/universe/filter',
            json={
                'sector': 'Technology',
                'region': 'North America',
                'min_esg': 80,
                'theme': 'Clean Energy',
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload['status'] == 'ok'
    assert payload['count'] == 1
    assert payload['items'][0]['ticker'] == 'TECH'


def test_analytics_endpoint_returns_timeseries_and_metrics(tmp_path: Path) -> None:
    db_path = tmp_path / 'analytics_test.db'
    engine = create_engine(f'sqlite:///{db_path}')
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as session:
        index_definition = IndexDefinition(index_id='GWAT', name='Global Water Index', description='Test analytics index')
        session.add(index_definition)
        session.flush()
        session.add_all(
            [
                DailyIndexAnalytics(
                    index_definition=index_definition,
                    as_of_date=date(2023, 1, 2),
                    total_return=0.015,
                    sector_weightings={'Industrials': 0.4, 'Utilities': 0.6},
                    aggregated_esg_score=76.2,
                    controversy_flags=['Environmental Incident'],
                ),
                DailyIndexAnalytics(
                    index_definition=index_definition,
                    as_of_date=date(2023, 1, 3),
                    total_return=0.022,
                    sector_weightings={'Industrials': 0.5, 'Utilities': 0.5},
                    aggregated_esg_score=77.4,
                    controversy_flags=[],
                ),
            ]
        )
        session.commit()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get(
            '/api/analytics/GWAT',
            params={
                'start_date': '2023-01-01',
                'end_date': '2023-01-31',
                'metrics_requested': ['performance', 'esg_rating', 'sector_allocation', 'controversies'],
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload['status'] == 'ok'
    assert payload['index_id'] == 'GWAT'
    assert len(payload['timeseries']) == 2
    assert payload['portfolio_metrics']['observations'] == 2
    assert payload['portfolio_metrics']['average_esg_score'] == 76.8


def test_analytics_endpoint_returns_404_for_unknown_index() -> None:
    response = client.get(
        '/api/analytics/UNKNOWN',
        params={'start_date': '2023-01-01', 'end_date': '2023-01-31'},
    )
    assert response.status_code == 404
