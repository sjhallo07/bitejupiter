from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.tool_requests import UniverseFilterRequest
from app.services.universe_service import UniverseService

router = APIRouter()


@router.post('/universe/filter')
def filter_universe(filters: UniverseFilterRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    items = [UniverseService.serialize_company(company) for company in UniverseService.filter_companies(db, filters)]
    return {
        'service': 'investment_universe',
        'status': 'ok',
        'filters': filters.model_dump(),
        'count': len(items),
        'items': items,
    }
