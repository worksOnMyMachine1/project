from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

PortfolioID = Annotated[int, Field(gt=0, strict=True)]
AssetName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=140)]
AssetType = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
City = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
AssetValue = Annotated[Decimal, Field(ge=0, max_digits=15, decimal_places=2)]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AssetCreate(RequestModel):
    portfolio_id: PortfolioID
    asset_name: AssetName
    asset_type: AssetType
    city: City
    asset_value: AssetValue
    acquired_on: date


class AssetUpdate(RequestModel):
    portfolio_id: PortfolioID | None = None
    asset_name: AssetName | None = None
    asset_type: AssetType | None = None
    city: City | None = None
    asset_value: AssetValue | None = None
    acquired_on: date | None = None

    @field_validator("*", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return value
