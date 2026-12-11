from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session


from models import Contract, Payout


class ContractRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, contract_id: int) -> Contract | None:
        statement = select(Contract).where(Contract.contract_id == contract_id)
        return self.session.scalars(statement).one_or_none()

    def list_by_asset(self, asset_id: int) -> list[Contract]:
        statement = (
            select(Contract)
            .where(Contract.asset_id == asset_id)
            .order_by(Contract.contract_id)
        )
        return list(self.session.scalars(statement))

    def add_payout(
        self,
        contract_id: int,
        payout_date: date,
        amount: Decimal,
        payout_reason: str,
    ) -> Payout:
        payout = Payout(
            contract_id=contract_id,
            payout_date=payout_date,
            amount=amount,
            payout_reason=payout_reason,
        )
        self.session.add(payout)
        self.session.flush()
        return payout