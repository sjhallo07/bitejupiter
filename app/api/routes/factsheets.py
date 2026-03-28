from fastapi import APIRouter

from app.schemas.tool_requests import FactsheetGenerateRequest

router = APIRouter()


@router.post('/factsheets/generate')
def generate_factsheet(payload: FactsheetGenerateRequest) -> dict:
    return {
        'service': 'factsheets',
        'status': 'scaffolded',
        'request': payload.model_dump(),
        'download_url': 'https://mockstorage.local/factsheet_demo.pdf'
    }
