def test_create_succeeds(client, asset_body):
    response = client.post("/api/assets", json=asset_body)
    assert response.status_code == 201
    assert response.get_json()["asset_name"] == asset_body["asset_name"]
    assert response.get_json()["asset_id"] > 0


def test_validation_error(client, asset_body):
    del asset_body["asset_name"]
    asset_body["asset_value"] = -1
    response = client.post("/api/assets", json=asset_body)
    assert response.status_code == 422
    details = response.get_json()["error"]["details"]
    assert "asset_name" in details
    assert "asset_value" in details


def test_get_missing_asset(client):
    response = client.get("/api/assets/999")
    assert response.status_code == 404
    assert response.get_json()["error"]["message"] == "Asset not found"


def test_delete_succeeds(client, asset_body):
    created = client.post("/api/assets", json=asset_body)
    asset_id = created.get_json()["asset_id"]
    response = client.delete(f"/api/assets/{asset_id}")
    assert response.status_code == 204
    assert response.data == b""
