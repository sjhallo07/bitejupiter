from app.db.base import Base
from app.db.session import engine
from app.models import analytics as _analytics_models  # noqa: F401
from app.models import universe as _universe_models  # noqa: F401


def create_all_tables() -> None:
    Base.metadata.create_all(bind=engine)