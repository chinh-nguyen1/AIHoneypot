# AIHoneypot SOC Dashboard cho Windows

1. Giải nén toàn bộ tệp ZIP.
2. Mở `AIHoneypot SOC Dashboard.exe` trong thư mục đã giải nén. App sẽ mở Docker Desktop khi cần, khởi động các dịch vụ AIHoneypot và đợi đến khi dashboard có dữ liệu.

Máy cần cài sẵn Docker Desktop và thư mục đồ án có `docker-compose.yml`, `compose.demo.yml` và `.env`. Tạo `.env` theo README chính trước lần chạy đầu tiên. App dùng thư mục đã chọn khi đóng gói. Khi chuyển sang máy khác, giải nén ZIP bên trong thư mục đồ án. Đóng cửa sổ SOC Dashboard vẫn giữ Docker và các dịch vụ chạy.

Nhấn Alt để hiện menu ứng dụng. Dùng Ctrl+1 để về Tổng quan, Ctrl+2 để mở màn hình mô phỏng sự kiện hoặc Ctrl+R để tải lại. Trợ lý SOC và Gemini dùng cấu hình của AI Engine trong Docker.

Để đóng gói từ mã nguồn trên Windows, chạy `npm ci` rồi `npm run package:windows` trong thư mục `desktop`. Kết quả nằm trong `desktop/dist`.
