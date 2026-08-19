"""
Định nghĩa vai trò (Role) và bảng phân quyền theo (method, path).

Bảng PERMISSIONS là "nguồn sự thật" duy nhất cho việc phân quyền - middleware
sẽ tra bảng này cho MỌI request đi qua, thay vì lặp lại logic kiểm tra role
ở từng endpoint. Muốn đổi quyền của một API, chỉ cần sửa một dòng ở đây.
"""
from enum import Enum


class Role(str, Enum):
    DISPATCHER = "DISPATCHER"          # Tổng đài viên / Điều phối
    DRIVER = "DRIVER"                  # Tài xế
    CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"  # Chăm sóc khách hàng


ALL_ROLES = {Role.DISPATCHER, Role.DRIVER, Role.CUSTOMER_SUPPORT}

# Khóa: (HTTP method viết hoa, đường dẫn chính xác)
# Giá trị: tập hợp các Role được phép gọi API đó.
# Các route KHÔNG có mặt trong bảng này (vd: /docs, /health) sẽ KHÔNG bị
# Middleware phân quyền chặn - mặc định coi là public / không nhạy cảm.
PERMISSIONS: dict[tuple[str, str], set[Role]] = {
    ("POST", "/api/v1/orders/assign"): {Role.DISPATCHER},
    ("PATCH", "/api/v1/orders/status"): {Role.DISPATCHER, Role.DRIVER},
    ("GET", "/api/v1/orders/track"): {Role.DISPATCHER, Role.DRIVER, Role.CUSTOMER_SUPPORT},
}
