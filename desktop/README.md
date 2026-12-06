# AIHoneypot SOC Dashboard cho Windows

1. Giải nén toàn bộ tệp ZIP.
2. Mở `AIHoneypot SOC Dashboard.exe` trong thư mục đã giải nén. App sẽ mở Docker Desktop khi cần, khởi động các dịch vụ AIHoneypot và đợi đến khi dashboard có dữ liệu.

Máy cần cài sẵn Docker Desktop và thư mục đồ án có `docker-compose.yml`, `compose.demo.yml` và `.env`. Tạo `.env` theo README chính trước lần chạy đầu tiên. App dùng thư mục đã chọn khi đóng gói. Khi chuyển sang máy khác, giải nén ZIP bên trong thư mục đồ án. Đóng cửa sổ SOC Dashboard vẫn giữ Docker và các dịch vụ chạy.

Nhấn Alt để hiện menu ứng dụng. Dùng Ctrl+1 để về Tổng quan, Ctrl+2 để mở màn hình mô phỏng sự kiện hoặc Ctrl+R để tải lại. Trợ lý SOC và Gemini dùng cấu hình của AI Engine trong Docker.

Dashboard mặc định tiếng Việt; chọn **Ngôn ngữ → Tiếng Việt / English** ở menu bên trái. App dùng cùng bản giao diện với Dashboard web và ghi nhớ lựa chọn khi mở lại. Tiêu đề mô phỏng, hướng dẫn xử lý và phần chọn tệp log được dịch trong app. Mã phân loại, mã nguồn phân tích (`Local_ML`, `Cloud_Gemini_LLM`), URI và nội dung log gốc được giữ nguyên để đối chiếu; trong chi tiết sự kiện có thêm mô tả tiếng Việt cho nguồn phân tích. Hộp thoại chọn tệp của Windows vẫn dùng ngôn ngữ hệ điều hành.

Từ phiên bản 1.3.0, có thể kết nối tới máy chủ bằng `soc-connection.json` đặt cạnh
file exe. Sao chép cấu hình mẫu đi kèm, điền SSH Host alias và link TechStore.
Chế độ `ssh` tự mở đường hầm đến Dashboard/API trên máy chủ, không bật Docker
local; báo lỗi khi cổng trùng hoặc SSH lỗi. Cần thiết lập khóa và xác nhận
fingerprint máy chủ bằng OpenSSH trước lần chạy đầu tiên. Xem
[hướng dẫn triển khai từ xa](../docs/REMOTE_DEPLOYMENT.md).

Để đóng gói từ mã nguồn trên Windows, chạy `npm ci` rồi `npm run package:windows` trong thư mục `desktop`. Kết quả nằm trong `desktop/dist`.
