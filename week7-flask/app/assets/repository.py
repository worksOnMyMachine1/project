from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Asset, Portfolio


class AssetRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Asset]:
        statement = select(Asset).order_by(Asset.asset_id)
        return list(self.session.scalars(statement))

    def get_by_id(self, asset_id: int) -> Asset | None:
        statement = select(Asset).where(Asset.asset_id == asset_id)
        return self.session.scalars(statement).one_or_none()

    def portfolio_exists(self, portfolio_id: int) -> bool:
        statement = select(Portfolio.portfolio_id).where(
            Portfolio.portfolio_id == portfolio_id
        )
        return self.session.scalar(statement) is not None

    def name_exists(
        self, portfolio_id: int, asset_name: str, exclude_id: int | None = None
    ) -> bool:
        statement = select(Asset.asset_id).where(
            Asset.portfolio_id == portfolio_id, Asset.asset_name == asset_name
        )
        if exclude_id is not None:
            statement = statement.where(Asset.asset_id != exclude_id)
        return self.session.scalar(statement) is not None

    def add(self, values: dict) -> Asset:
        asset = Asset(**values)
        self.session.add(asset)
        self.session.flush()
        self.session.refresh(asset)
        return asset

    def update(self, asset: Asset, values: dict) -> None:
        for field, value in values.items():
            setattr(asset, field, value)

    def delete(self, asset: Asset) -> None:
        self.session.delete(asset)

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()

