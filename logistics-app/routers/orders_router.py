"""
Router xử lý nghiệp vụ đơn hàng. Việc phân quyền theo vai trò đã được xử lý
tập trung ở RoleCheckMiddleware, nên các hàm dưới đây KHÔNG cần kiểm tra
lại role - chỉ tập trung vào logic nghiệp vụ.

Dữ liệu đơn hàng được giả lập bằng bộ nhớ (in-memory) theo đúng phạm vi bài
tập (tập trung vào logic phân quyền + CORS, không yêu cầu kết nối DB thật).
"""
from fastapi import APIRouter, Request

from schemas.schemas import (
    AssignOrderRequest,
    OrderActionResponse,
    OrderTrackResponse,
    UpdateOrderStatusRequest,
)

router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])

# Kho dữ liệu đơn hàng giả lập: order_id -> {status, assigned_driver}
_ORDERS_DB: dict[str, dict] = {
    "ORD-1001": {"status": "PENDING", "assigned_driver": None},
    "ORD-1002": {"status": "IN_TRANSIT", "assigned_driver": "DRV-207"},
}


@router.post("/assign", response_model=OrderActionResponse, summary="[DISPATCHER] Gán đơn hàng cho tài xế")
def assign_order(payload: AssignOrderRequest, request: Request):
    order = _ORDERS_DB.setdefault(payload.order_id, {"status": "PENDING", "assigned_driver": None})
    order["assigned_driver"] = payload.driver_id
    order["status"] = "ASSIGNED"
    return OrderActionResponse(
        status="OK",
        order_id=payload.order_id,
        detail=f"Đơn hàng đã được gán cho tài xế {payload.driver_id}",
        performed_by_role=getattr(request.state, "role", None),
    )


@router.patch("/status", response_model=OrderActionResponse, summary="[DISPATCHER, DRIVER] Cập nhật trạng thái đơn")
def update_order_status(payload: UpdateOrderStatusRequest, request: Request):
    order = _ORDERS_DB.setdefault(payload.order_id, {"status": "PENDING", "assigned_driver": None})
    order["status"] = payload.status
    return OrderActionResponse(
        status="OK",
        order_id=payload.order_id,
        detail=f"Trạng thái đơn hàng đã được cập nhật thành {payload.status}",
        performed_by_role=getattr(request.state, "role", None),
    )


@router.get("/track", response_model=OrderTrackResponse, summary="[Tất cả vai trò] Xem tiến trình đơn hàng")
def track_order(order_id: str, request: Request):
    order = _ORDERS_DB.get(order_id, {"status": "NOT_FOUND"})
    return OrderTrackResponse(
        order_id=order_id,
        current_status=order["status"],
        performed_by_role=getattr(request.state, "role", None),
    )
