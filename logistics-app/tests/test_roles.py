from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

ROLE_HEADER = "X-Role-Identity"


# --- Kịch bản 1 (bắt buộc theo đề bài): DRIVER gọi /orders/assign -> 403 ---
def test_scenario1_driver_call_assign_is_rejected():
    response = client.post(
        "/api/v1/orders/assign",
        json={"order_id": "ORD-1001", "driver_id": "DRV-207"},
        headers={ROLE_HEADER: "DRIVER"},
    )
    assert response.status_code == 403
    assert response.json() == {
        "status": "Rejected",
        "reason": "Unauthorized action for this role",
    }


# --- Kịch bản 2 (bắt buộc theo đề bài): DISPATCHER gọi /orders/assign -> 200 ---
def test_scenario2_dispatcher_call_assign_is_allowed():
    response = client.post(
        "/api/v1/orders/assign",
        json={"order_id": "ORD-1001", "driver_id": "DRV-207"},
        headers={ROLE_HEADER: "DISPATCHER"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "OK"
    assert body["performed_by_role"] == "DISPATCHER"


# --- Các kịch bản bổ sung để phủ đầy đủ ma trận phân quyền ---


def test_customer_support_call_assign_is_rejected():
    response = client.post(
        "/api/v1/orders/assign",
        json={"order_id": "ORD-1001", "driver_id": "DRV-207"},
        headers={ROLE_HEADER: "CUSTOMER_SUPPORT"},
    )
    assert response.status_code == 403


def test_missing_role_header_is_rejected():
    response = client.post(
        "/api/v1/orders/assign", json={"order_id": "ORD-1001", "driver_id": "DRV-207"}
    )
    assert response.status_code == 403


def test_unknown_role_value_is_rejected():
    response = client.post(
        "/api/v1/orders/assign",
        json={"order_id": "ORD-1001", "driver_id": "DRV-207"},
        headers={ROLE_HEADER: "SUPER_ADMIN_HACK"},
    )
    assert response.status_code == 403


def test_driver_can_update_order_status():
    response = client.patch(
        "/api/v1/orders/status",
        json={"order_id": "ORD-1002", "status": "DELIVERED"},
        headers={ROLE_HEADER: "DRIVER"},
    )
    assert response.status_code == 200


def test_dispatcher_can_update_order_status():
    response = client.patch(
        "/api/v1/orders/status",
        json={"order_id": "ORD-1002", "status": "IN_TRANSIT"},
        headers={ROLE_HEADER: "DISPATCHER"},
    )
    assert response.status_code == 200


def test_customer_support_cannot_update_order_status():
    response = client.patch(
        "/api/v1/orders/status",
        json={"order_id": "ORD-1002", "status": "DELIVERED"},
        headers={ROLE_HEADER: "CUSTOMER_SUPPORT"},
    )
    assert response.status_code == 403


def test_all_three_roles_can_track_order():
    for role in ("DISPATCHER", "DRIVER", "CUSTOMER_SUPPORT"):
        response = client.get(
            "/api/v1/orders/track",
            params={"order_id": "ORD-1002"},
            headers={ROLE_HEADER: role},
        )
        assert response.status_code == 200, f"role {role} should be allowed"


def test_track_without_role_header_is_rejected():
    response = client.get("/api/v1/orders/track", params={"order_id": "ORD-1002"})
    assert response.status_code == 403


def test_health_endpoint_not_blocked_by_role_middleware():
    response = client.get("/health")
    assert response.status_code == 200
