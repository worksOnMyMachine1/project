import os, sys
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import make_engine
from models import Payout
from repository import ContractRepository


@pytest.fixture
def session():
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("Set DATABASE_URL to a migrated database with the Week 4 seed data")

    engine = make_engine()
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                with Session(connection, join_transaction_mode="create_savepoint") as session:
                    yield session
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def test_get_by_id(session):
    repository = ContractRepository(session)
    contract = repository.get_by_id(1)

    assert contract is not None
    assert contract.contract_code == "CR-2026-001"
    assert repository.get_by_id(999_999) is None


def test_list_by_asset(session):
    repository = ContractRepository(session)

    assert [contract.contract_id for contract in repository.list_by_asset(1)] == [1]
    assert repository.list_by_asset(999_999) == []


def test_add_payout_gets_id_and_can_be_rolled_back(session):
    repository = ContractRepository(session)
    payout_date = date(2026, 1, 15)
    payout = repository.add_payout(1, payout_date, Decimal("123.45"), "Test payout")

    payout_id = payout.payout_id
    statement = select(Payout.contract_id, Payout.payout_date, Payout.amount).where(
        Payout.payout_id == payout_id
    )
    assert payout_id is not None
    assert session.execute(statement).one() == (1, payout_date, Decimal("123.45"))

    session.rollback()
    assert session.scalars(select(Payout).where(Payout.payout_id == payout_id)).first() is None