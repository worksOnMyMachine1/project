from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from db import make_engine
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import Contract

def show_payouts(engine, statement):
    with Session(engine) as session:
        for contract in session.scalars(statement):
            print(f"{contract.contract_code}:")
            for payout in contract.payouts:
                print(f"  {payout.payout_date}: {payout.amount:.2f}")

def main() -> None:
    engine = make_engine(echo=True)
    contracts = select(Contract).order_by(Contract.contract_id)
    try:
        print("Lazy loading")
        show_payouts(engine, contracts)
        print("\nWith selectinload")
        show_payouts(engine, contracts.options(selectinload(Contract.payouts)))
    finally:
        engine.dispose()

if __name__ == "__main__":
    main()