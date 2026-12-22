from fastapi.testclient import TestClient

from racerapi.core.bootstrap import create_app


def test_unexpected_exception_returns_safe_error_contract():
    app = create_app(discover_builtin_modules=False)

    @app.get("/_test/unexpected")
    def unexpected():
        raise RuntimeError("database password must never be returned")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/_test/unexpected", headers={"x-request-id": "safe-500"})

    assert response.status_code == 500
    assert response.headers["x-request-id"] == "safe-500"
    assert response.json() == {
        "error": {
            "code": "internal_server_error",
            "message": "An unexpected error occurred",
            "request_id": "safe-500",
        }
    }
    assert "database password" not in response.text
