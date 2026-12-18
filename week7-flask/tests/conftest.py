import logging
from datetime import date

import pytest

from app import create_app
from app.models import Base, Company, Portfolio


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    logger = logging.getLogger("app")
    old_handlers = logger.handlers[:]
    old_level = logger.level
    old_propagate = logger.propagate
    app = create_app("testing")
    engine = app.extensions["asset_engine"]
    Base.metadata.create_all(engine)
    with app.extensions["asset_session_factory"].begin() as session:
        company = Company(company_id=1, company_name="Example Co", industry="Risk", headquarters_city="Mumbai")
        session.add(company)
        session.add(Portfolio(portfolio_id=1, company_id=1, portfolio_name="Main"))
    yield app
    engine.dispose()
    logger.handlers = old_handlers
    logger.setLevel(old_level)
    logger.propagate = old_propagate


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def asset_body():
    return {
        "portfolio_id": 1,
        "asset_name": "Office Tower",
        "asset_type": "Property",
        "city": "Mumbai",
        "asset_value": "1250000.50",
        "acquired_on": date(2026, 1, 15).isoformat(),
    }
