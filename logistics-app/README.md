# FlashMove Logistics API — Phân quyền điều phối đơn hàng & CORS

API bảo vệ hệ thống giao vận FlashMove bằng **Python + FastAPI**:
- Phân quyền theo vai trò (DISPATCHER / DRIVER / CUSTOMER_SUPPORT) qua một
  **Custom Middleware** duy nhất, tra bảng phân quyền tập trung — không lặp
  lại logic kiểm tra role trong từng endpoint.
- Cấu hình **CORS Whitelist đa domain**, chỉ chấp nhận đúng 2 domain nội bộ
  (`driver.flashmove.io`, `hub.flashmove.io`), chặn mọi domain lạ (kể cả
  `localhost` chưa khai báo).

## 1. Cài đặt

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Chạy chương trình

```bash
uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Kiểm tra tình trạng hệ thống: `GET /health`

## 3. Chạy test

```bash
pytest -v
```

## 4. Vai trò & Header xác định vai trò

Vì bài tập tập trung vào logic phân quyền + CORS, vai trò được giả lập bằng
header `X-Role-Identity` gửi kèm mỗi request (thay cho việc giải mã JWT/DB
người dùng thật). Giá trị hợp lệ: `DISPATCHER`, `DRIVER`, `CUSTOMER_SUPPORT`.

## 5. Bảng phân quyền API

| Method | Endpoint | Vai trò được phép | Mô tả |
|--------|----------|--------------------|-------|
| POST | `/api/v1/orders/assign` | `DISPATCHER` | Gán đơn hàng cho tài xế |
| PATCH | `/api/v1/orders/status` | `DISPATCHER`, `DRIVER` | Cập nhật trạng thái đơn hàng |
| GET | `/api/v1/orders/track` | `DISPATCHER`, `DRIVER`, `CUSTOMER_SUPPORT` | Xem tiến trình đơn hàng |

Bảng này được định nghĩa **một lần duy nhất** tại `core/permissions.py` và
được `middleware/role_middleware.py` tra cứu cho mọi request — thêm/sửa
endpoint mới chỉ cần cập nhật bảng này, không cần đụng vào middleware.

Vai trò/route không có trong bảng (ví dụ `/health`, `/docs`) mặc định không
bị middleware phân quyền chặn.

## 6. Kịch bản kiểm thử (đề bài yêu cầu)

### Kịch bản 1 — Chặn quyền
```bash
curl -i -X POST http://127.0.0.1:8000/api/v1/orders/assign \
  -H "X-Role-Identity: DRIVER" \
  -H "Content-Type: application/json" \
  -d '{"order_id":"ORD-1001","driver_id":"DRV-207"}'
```
Kết quả: `403 Forbidden`
```json
{"status": "Rejected", "reason": "Unauthorized action for this role"}
```

### Kịch bản 2 — Duyệt quyền
```bash
curl -i -X POST http://127.0.0.1:8000/api/v1/orders/assign \
  -H "X-Role-Identity: DISPATCHER" \
  -H "Content-Type: application/json" \
  -d '{"order_id":"ORD-1001","driver_id":"DRV-207"}'
```
Kết quả: `200 OK`

### Kịch bản 3 — CORS domain lạ
```bash
curl -i http://127.0.0.1:8000/api/v1/orders/track?order_id=ORD-1001 \
  -H "X-Role-Identity: DISPATCHER" \
  -H "Origin: https://evil-competitor.com"
```
Kết quả: Response **không có** header `Access-Control-Allow-Origin` — trình
duyệt của người dùng sẽ tự chặn việc đọc dữ liệu trả về dù server vẫn xử lý
request ở phía sau (đúng cơ chế CORS: bảo vệ ở phía trình duyệt, không phải
tường lửa chặn server).

So sánh với domain hợp lệ:
```bash
curl -i http://127.0.0.1:8000/api/v1/orders/track?order_id=ORD-1001 \
  -H "X-Role-Identity: DISPATCHER" \
  -H "Origin: https://hub.flashmove.io"
```
Kết quả: có header `Access-Control-Allow-Origin: https://hub.flashmove.io`.

Cả 3 kịch bản trên và các trường hợp mở rộng (thiếu header, role không tồn
tại, preflight OPTIONS, method/localhost bị từ chối...) đã được viết thành
test tự động trong `tests/test_roles.py` và `tests/test_cors.py`.

## 7. Cấu trúc thư mục

```
logistics-app/
├── main.py                     # Khởi tạo app, đăng ký middleware theo đúng thứ tự
├── core/
│   ├── permissions.py          # Enum Role + bảng PERMISSIONS (method, path) -> roles
│   └── cors_config.py          # Danh sách origin/method/header được whitelist
├── middleware/
│   └── role_middleware.py      # Custom Middleware: tra bảng, chặn 403 nếu sai quyền
├── schemas/schemas.py          # Pydantic request/response
├── routers/orders_router.py    # 3 endpoint nghiệp vụ (assign / status / track)
├── tests/
│   ├── test_roles.py           # Test phân quyền (bao gồm 2 kịch bản bắt buộc)
│   └── test_cors.py            # Test CORS whitelist (bao gồm kịch bản 3 bắt buộc)
└── requirements.txt
```

## 8. Thứ tự middleware & luồng xử lý request

```
Frontend (driver.flashmove.io / hub.flashmove.io)
        │
        ▼
CORSMiddleware            (whitelist origin/method/header, xử lý preflight OPTIONS)
        │
        ▼
RoleCheckMiddleware        (custom - tra bảng PERMISSIONS theo method + path)
        │
        ▼
Router (orders_router)     (logic nghiệp vụ, không cần kiểm tra lại role)
        │
        ▼
Response
```

`RoleCheckMiddleware` luôn bỏ qua request `OPTIONS` để không phá vỡ cơ chế
preflight của CORS; việc chặn domain lạ hoàn toàn do `CORSMiddleware` đảm
nhiệm thông qua việc không gắn header `Access-Control-Allow-Origin`.
