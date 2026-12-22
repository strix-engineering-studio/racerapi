from fastapi.testclient import TestClient
from task_api.main import app

client = TestClient(app)


def test_task_crud_and_error_contract():
    created = client.post("/tasks", json={"title": "Document the API"})
    assert created.status_code == 201
    task_id = created.json()["id"]

    fetched = client.get(f"/tasks/{task_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Document the API"

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert any(task["id"] == task_id for task in listed.json())

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204

    missing = client.get(f"/tasks/{task_id}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "not_found"
    assert missing.headers["x-request-id"] == missing.json()["error"]["request_id"]


def test_invalid_task_payload_uses_validation_contract():
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["details"]
