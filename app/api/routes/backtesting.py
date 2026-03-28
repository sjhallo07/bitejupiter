from fastapi import APIRouter

from app.schemas.tool_requests import BacktestRequest

router = APIRouter()


@router.post('/backtest/run')
def run_backtest(payload: BacktestRequest) -> dict:
    return {
        'service': 'backtesting',
        'status': 'scaffolded',
        'request': payload.model_dump(),
        'stats': {},
        'equity_curve': []
    }
