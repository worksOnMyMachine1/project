from sqlalchemy.exc import IntegrityError

from app.errors import APIError


def asset_data(asset) -> dict:
    return {
        "asset_id": asset.asset_id,
        "portfolio_id": asset.portfolio_id,
        "asset_name": asset.asset_name,
        "asset_type": asset.asset_type,
        "city": asset.city,
        "asset_value": format(asset.asset_value, ".2f"),
        "acquired_on": asset.acquired_on.isoformat(),
        "created_at": asset.created_at.isoformat(),
    }


class AssetService:
    def __init__(self, repository):
        self.repository = repository

    def list_assets(self) -> list[dict]:
        return [asset_data(asset) for asset in self.repository.list_all()]

    def get_asset(self, asset_id: int) -> dict:
        return asset_data(self._find_asset(asset_id))

    def create_asset(self, values: dict) -> dict:
        def create():
            self._check_portfolio(values["portfolio_id"])
            self._check_name(values["portfolio_id"], values["asset_name"])
            return self.repository.add(values)

        return asset_data(self._write(create))

    def update_asset(self, asset_id: int, values: dict) -> dict:
        if not values:
            raise APIError("Validation failed", 422, {"body": ["Provide at least one field"]})

        def update():
            asset = self._find_asset(asset_id)
            portfolio_id = values.get("portfolio_id", asset.portfolio_id)
            asset_name = values.get("asset_name", asset.asset_name)
            self._check_portfolio(portfolio_id)
            self._check_name(portfolio_id, asset_name, exclude_id=asset_id)
            self.repository.update(asset, values)
            return asset

        return asset_data(self._write(update))

    def delete_asset(self, asset_id: int) -> None:
        def delete():
            self.repository.delete(self._find_asset(asset_id))

        self._write(delete)

    def _find_asset(self, asset_id):
        asset = self.repository.get_by_id(asset_id)
        if asset is None:
            raise APIError("Asset not found", 404)
        return asset

    def _check_portfolio(self, portfolio_id):
        if not self.repository.portfolio_exists(portfolio_id):
            raise APIError("Portfolio not found", 404)

    def _check_name(self, portfolio_id, asset_name, exclude_id=None):
        if self.repository.name_exists(portfolio_id, asset_name, exclude_id):
            raise APIError("Asset name already exists in this portfolio", 409)

    def _write(self, action):
        try:
            result = action()
            self.repository.commit()
            return result
        except IntegrityError as error:
            self.repository.rollback()
            raise APIError("Asset conflicts with existing or related data", 409) from error
        except Exception:
            self.repository.rollback()
            raise
