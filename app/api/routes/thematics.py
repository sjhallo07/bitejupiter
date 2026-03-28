from fastapi import APIRouter

from app.schemas.tool_requests import ThematicExposureRequest

router = APIRouter()


@router.post('/thematics/exposure')
def get_thematic_exposure(payload: ThematicExposureRequest) -> dict:
    return {
        'service': 'thematics',
        'status': 'scaffolded',
        'request': payload.model_dump(),
        'exposures': {}
    }
