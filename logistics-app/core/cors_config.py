"""
Cấu hình CORS Whitelist đa domain cho hệ thống FlashMove.

Chỉ 2 domain chính thức được phép gọi API:
- https://driver.flashmove.io   (Driver App)
- https://hub.flashmove.io      (Coordinator Dashboard)

Mọi domain khác (kể cả localhost không khai báo, hay domain lạ như
evil-competitor.com) sẽ KHÔNG nhận được header Access-Control-Allow-Origin
trong response -> trình duyệt sẽ tự chặn việc đọc dữ liệu trả về.
"""

ALLOWED_ORIGINS: list[str] = [
    "https://driver.flashmove.io",
    "https://hub.flashmove.io",
]

# Chỉ cho phép các method "an toàn" theo yêu cầu bài toán.
ALLOWED_METHODS: list[str] = ["GET", "POST", "PATCH"]

# Header nghiệp vụ X-Role-Identity bắt buộc phải được whitelist, nếu không
# trình duyệt sẽ chặn ngay ở bước preflight trước khi request thật được gửi.
ALLOWED_HEADERS: list[str] = ["Content-Type", "X-Role-Identity"]
