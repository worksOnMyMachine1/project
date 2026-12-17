from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import make_engine

from models import Asset, Company, Contract, Payout, Portfolio


portfolio_value = func.sum(Asset.asset_value).label("portfolio_asset_value")
average_asset_value = select(func.avg(Asset.asset_value)).scalar_subquery()

STATEMENTS = {
    # 1. List registered companies.
    1: select(
        Company.company_id,
        Company.company_name,
        Company.industry,
        Company.headquarters_city,
    ),
    # 2. Find assets in Mumbai.
    2: select(
        Asset.asset_id, Asset.asset_name, Asset.asset_type, Asset.city, Asset.asset_value
    ).where(Asset.city == "Mumbai"),
    # 3. Sort assets by value, highest first.
    3: select(Asset.asset_name, Asset.city, Asset.asset_value)
    .order_by(Asset.asset_value.desc()),
    # 4. Find the five contracts with the latest start dates.
    4: select(
        Contract.contract_code,
        Contract.start_date,
        Contract.end_date,
        Contract.premium,
        Contract.status,
    )
    .order_by(Contract.start_date.desc())
    .limit(5),
    # 5. Match portfolios to their companies.
    5: select(Company.company_name, Portfolio.portfolio_name, Portfolio.risk_strategy)
    .select_from(Company)
    .join(Portfolio, Portfolio.company_id == Company.company_id)
    .order_by(Company.company_name, Portfolio.portfolio_name),
    # 7. Find empty portfolios. outerjoin() makes a LEFT OUTER JOIN.
    7: select(Portfolio.portfolio_id, Portfolio.portfolio_name, Company.company_name)
    .select_from(Portfolio)
    .join(Company, Company.company_id == Portfolio.company_id)
    .outerjoin(Asset, Asset.portfolio_id == Portfolio.portfolio_id)
    .where(Asset.asset_id.is_(None)),
    # 8. Count and sum payouts, including zero for contracts with no payouts.
    8: select(
        Contract.contract_code,
        func.count(Payout.payout_id).label("payout_count"),
        func.coalesce(func.sum(Payout.amount), Decimal("0.00")).label("total_payout"),
    )
    .select_from(Contract)
    .outerjoin(Payout, Payout.contract_id == Contract.contract_id)
    .group_by(Contract.contract_id, Contract.contract_code)
    .order_by(Contract.contract_code),
    # 10. Keep portfolios whose total asset value exceeds 20 million.
    10: select(Portfolio.portfolio_name, portfolio_value)
    .select_from(Portfolio)
    .join(Asset, Asset.portfolio_id == Portfolio.portfolio_id)
    .group_by(Portfolio.portfolio_id, Portfolio.portfolio_name)
    .having(portfolio_value > Decimal("20000000.00"))
    .order_by(portfolio_value.desc()),
    # 13. Find assets worth more than the overall average.
    13: select(Asset.asset_name, Asset.city, Asset.asset_value)
    .where(Asset.asset_value > average_asset_value)
    .order_by(Asset.asset_value.desc()),
    # 18. Find contracts with no payout rows.
    18: select(Contract.contract_code, Contract.premium)
    .select_from(Contract)
    .outerjoin(Payout, Payout.contract_id == Contract.contract_id)
    .where(Payout.payout_id.is_(None)),
}


def main() -> None:
    engine = make_engine(echo=True)
    with Session(engine) as session:
        for number, statement in STATEMENTS.items():
            print(f"--- Week 4 query {number} ---", flush=True)
            for row in session.execute(statement):
                print(tuple(row))


if __name__ == "__main__":
    main()