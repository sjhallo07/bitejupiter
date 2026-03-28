from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi import Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.tool_requests import AnalyticsQueryRequest
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get('/analytics/{index_id}')
def get_analytics(
    index_id: str,
    start_date: str,
    end_date: str,
    metrics_requested: list[str] = Query(default=[]),
    db: Session = Depends(get_db),
) -> dict:
    request = AnalyticsQueryRequest(
        start_date=start_date,
        end_date=end_date,
        metrics_requested=metrics_requested,
    )
    start = date.fromisoformat(request.start_date)
    end = date.fromisoformat(request.end_date)
    index_definition, rows = AnalyticsService.get_index_timeseries(db, index_id, start, end)
    if index_definition is None:
        raise HTTPException(status_code=404, detail=f'Index {index_id} not found')

    serialized_rows = [AnalyticsService.serialize_row(row) for row in rows]
    return {
        'service': 'analytics',
        'status': 'ok',
        'index_id': index_id,
        'index_name': index_definition.name,
        'start_date': request.start_date,
        'end_date': request.end_date,
        'metrics_requested': request.metrics_requested,
        'timeseries': serialized_rows,
        'portfolio_metrics': AnalyticsService.build_portfolio_metrics(rows)
    }
