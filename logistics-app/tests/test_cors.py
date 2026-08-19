from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

ROLE_HEADER = "X-Role-Identity"


def test_allowed_origin_driver_app_gets_cors_header():
    response = client.get(
        "/api/v1/orders/track",
        params={"order_id": "ORD-1001"},
        headers={ROLE_HEADER: "DRIVER", "Origin": "https://driver.flashmove.io"},
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "https://driver.flashmove.io"


def test_allowed_origin_hub_dashboard_gets_cors_header():
    response = client.get(
        "/api/v1/orders/track",
        params={"order_id": "ORD-1001"},
        headers={ROLE_HEADER: "DISPATCHER", "Origin": "https://hub.flashmove.io"},
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "https://hub.flashmove.io"


# --- Kịch bản 3 (bắt buộc theo đề bài): domain lạ không được cấp CORS header ---
def test_scenario3_unknown_origin_gets_no_cors_header():
    response = client.get(
        "/api/v1/orders/track",
        params={"order_id": "ORD-1001"},
        headers={ROLE_HEADER: "DISPATCHER", "Origin": "https://evil-competitor.com"},
    )
    # Request vẫn có thể được xử lý ở server, nhưng KHÔNG được cấp header CORS
    # -> trình duyệt của người dùng sẽ chặn việc đọc response này.
    assert "access-control-allow-origin" not in {
        k.lower() for k in response.headers.keys()
    }


def test_unregistered_localhost_origin_gets_no_cors_header():
    response = client.get(
        "/api/v1/orders/track",
        params={"order_id": "ORD-1001"},
        headers={ROLE_HEADER: "DISPATCHER", "Origin": "http://localhost:3000"},
    )
    assert "access-control-allow-origin" not in {
        k.lower() for k in response.headers.keys()
    }


def test_preflight_allowed_origin_and_method_succeeds():
    response = client.options(
        "/api/v1/orders/assign",
        headers={
            "Origin": "https://hub.flashmove.io",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-role-identity",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "https://hub.flashmove.io"


def test_preflight_disallowed_origin_gets_no_cors_header():
    response = client.options(
        "/api/v1/orders/assign",
        headers={
            "Origin": "https://evil-competitor.com",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert "access-control-allow-origin" not in {
        k.lower() for k in response.headers.keys()
    }


def test_preflight_disallowed_method_is_rejected():
    response = client.options(
        "/api/v1/orders/assign",
        headers={
            "Origin": "https://hub.flashmove.io",
            "Access-Control-Request-Method": "DELETE",
        },
    )
    # Starlette CORSMiddleware trả 400 khi method không nằm trong allow_methods
    assert response.status_code == 400
