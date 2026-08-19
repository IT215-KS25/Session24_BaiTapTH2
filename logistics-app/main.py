"""
FlashMove Logistics API - điểm khởi động ứng dụng.

Thứ tự middleware (Starlette thực thi middleware thêm SAU CÙNG là lớp NGOÀI
CÙNG): ta thêm RoleCheckMiddleware trước, CORSMiddleware sau, để CORSMiddleware
là lớp ngoài cùng - xử lý preflight (OPTIONS) và gắn header CORS trước khi
request đi vào middleware phân quyền / router.

Frontend (driver.flashmove.io / hub.flashmove.io)
        │
        ▼
CORSMiddleware            (whitelist origin, method, header)
        │
        ▼
RoleCheckMiddleware        (custom - tra bảng PERMISSIONS theo method+path)
        │
        ▼
Router (orders_router)
        │
        ▼
Response
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.cors_config import ALLOWED_HEADERS, ALLOWED_METHODS, ALLOWED_ORIGINS
from middleware.role_middleware import RoleCheckMiddleware
from routers import orders_router

app = FastAPI(
    title="FlashMove Logistics API",
    description=(
        "API điều phối đơn hàng cho hệ thống giao vận FlashMove - phân quyền "
        "theo vai trò (DISPATCHER / DRIVER / CUSTOMER_SUPPORT) qua Custom "
        "Middleware, cấu hình CORS Whitelist cho 2 domain chính thức."
    ),
    version="1.0.0",
)

# 1) Middleware phân quyền (được thêm trước -> nằm phía trong)
app.add_middleware(RoleCheckMiddleware)

# 2) CORS Middleware (được thêm sau -> nằm ngoài cùng, xử lý preflight trước)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=ALLOWED_METHODS,
    allow_headers=ALLOWED_HEADERS,
)

app.include_router(orders_router.router)


@app.get("/health", tags=["System"], summary="Kiểm tra tình trạng hệ thống")
def health_check() -> dict:
    return {"status": "ok", "service": "flashmove-logistics-api"}
