from fastapi import APIRouter

from app.schemas.tool_requests import ReferenceDataLookupRequest

router = APIRouter()


@router.get('/refdata/search')
def search_refdata(q: str) -> dict:
    return {'service': 'refdata', 'status': 'scaffolded', 'query': q, 'results': []}


@router.post('/refdata/lookup')
def lookup_reference_data(payload: ReferenceDataLookupRequest) -> dict:
    return {'service': 'refdata', 'status': 'scaffolded', 'query': payload.query, 'results': []}


@router.get('/refdata/instruments/{isin}')
def get_instrument(isin: str) -> dict:
    return {'service': 'refdata', 'status': 'scaffolded', 'isin': isin, 'instrument': None}
