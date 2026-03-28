from fastapi import APIRouter

from app.api.routes import analytics, assistant, backtesting, factsheets, rag, refdata, thematics, universe

api_router = APIRouter(prefix='/api')
api_router.include_router(assistant.router, tags=['assistant'])
api_router.include_router(rag.router, tags=['rag'])
api_router.include_router(universe.router, tags=['universe'])
api_router.include_router(analytics.router, tags=['analytics'])
api_router.include_router(factsheets.router, tags=['factsheets'])
api_router.include_router(backtesting.router, tags=['backtesting'])
api_router.include_router(thematics.router, tags=['thematics'])
api_router.include_router(refdata.router, tags=['refdata'])
