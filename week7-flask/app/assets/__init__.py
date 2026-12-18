from app.assets.repository import AssetRepository
from app.assets.service import AssetService
from app.db import get_session


def get_asset_service() -> AssetService:
    return AssetService(AssetRepository(get_session()))
