from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.db.init_db import create_all_tables


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_all_tables()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(api_router)


@app.get('/health', tags=['system'])
def healthcheck() -> dict[str, str]:
    return {'status': 'ok', 'app': settings.app_name, 'env': settings.app_env}
