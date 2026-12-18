from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.assets import get_asset_service
from app.assets.schemas import AssetCreate, AssetUpdate
from app.errors import APIError

assets_bp = Blueprint("assets", __name__)


def read_body(schema):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise APIError("Validation failed", 422, {"body": ["Expected a JSON object"]})
    try:
        return schema.model_validate(body).model_dump(exclude_unset=True)
    except ValidationError as error:
        details = {}
        for item in error.errors(include_url=False, include_input=False, include_context=False):
            field = ".".join(str(part) for part in item["loc"]) or "body"
            details.setdefault(field, []).append(item["msg"])
        raise APIError("Validation failed", 422, details) from error


@assets_bp.get("")
def list_assets():
    return jsonify(get_asset_service().list_assets()), 200


@assets_bp.get("/<int:asset_id>")
def get_asset(asset_id):
    return jsonify(get_asset_service().get_asset(asset_id)), 200


@assets_bp.post("")
def create_asset():
    values = read_body(AssetCreate)
    return jsonify(get_asset_service().create_asset(values)), 201


@assets_bp.put("/<int:asset_id>")
def update_asset(asset_id):
    values = read_body(AssetUpdate)
    return jsonify(get_asset_service().update_asset(asset_id, values)), 200


@assets_bp.delete("/<int:asset_id>")
def delete_asset(asset_id):
    get_asset_service().delete_asset(asset_id)
    return "", 204
