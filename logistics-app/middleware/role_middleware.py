"""
Custom Middleware phân quyền theo vai trò (Role-Based Access Control).

Cách hoạt động:
1. Bỏ qua request OPTIONS - đây là preflight của CORS, phải luôn được cho
   qua để CORSMiddleware xử lý, KHÔNG được yêu cầu header X-Role-Identity ở
   bước này (nếu không trình duyệt sẽ không bao giờ gửi được request thật).
2. Tra bảng PERMISSIONS theo (method, path) của request.
   - Nếu route không có trong bảng -> coi là không nhạy cảm, cho qua.
   - Nếu route có trong bảng -> bắt buộc phải có header X-Role-Identity và
     giá trị đó phải nằm trong danh sách role được phép.
3. Vai trò không hợp lệ / không đủ quyền -> chặn ngay, trả 403 kèm JSON
   {"status": "Rejected", "reason": "Unauthorized action for this role"}.

Vì tra bảng theo (method, path) một cách tổng quát, middleware này áp dụng
cho MỌI endpoint hiện có và cả endpoint được thêm sau này mà không cần sửa
lại middleware - đáp ứng yêu cầu chặn tập trung trên các route động.
"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from core.permissions import PERMISSIONS

ROLE_HEADER = "X-Role-Identity"


class RoleCheckMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1) Không bao giờ chặn preflight CORS
        if request.method == "OPTIONS":
            return await call_next(request)

        # 2) Tra bảng phân quyền theo (method, path)
        required_roles = PERMISSIONS.get((request.method, request.url.path))

        # Route không nằm trong bảng phân quyền -> không bị middleware này chặn
        if required_roles is None:
            return await call_next(request)

        # 3) Bóc tách vai trò từ header
        role_value = request.headers.get(ROLE_HEADER)

        allowed_role_values = {role.value for role in required_roles}
        if role_value not in allowed_role_values:
            return JSONResponse(
                status_code=403,
                content={"status": "Rejected", "reason": "Unauthorized action for this role"},
            )

        # Gắn role đã xác thực vào request.state để endpoint dùng lại nếu cần
        request.state.role = role_value
        return await call_next(request)
