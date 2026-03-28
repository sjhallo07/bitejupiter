from fastapi import APIRouter

from app.assistant.tooling import get_assistant_configuration

router = APIRouter()


@router.get('/assistant/config')
def assistant_config() -> dict:
    return get_assistant_configuration()
