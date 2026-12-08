# AIHoneypot · Capstone 1

AIHoneypot thu thập và phân loại sự kiện web để người quản trị SOC theo dõi và xử lý. Bản trình diễn gồm TechStore, Dashboard, trang sự kiện mô phỏng và ứng dụng Windows. Mục Website cho phép nhập access log hoặc nhận log theo từng nguồn.

## Chạy bản demo

Cần Docker Desktop với Linux containers và Docker Compose hỗ trợ `!override` (2.24.4 trở lên). Mở PowerShell tại thư mục đồ án.

```powershell
Copy-Item -LiteralPath .env.example -Destination .env
```

Chỉ tạo `.env` ở lần cài đầu tiên. Mở tệp, thay hai mật khẩu MySQL mẫu, rồi chạy:

```powershell
docker compose -f docker-compose.yml -f compose.demo.yml up -d --build database decoy_web ai_engine log_pipeline frontend_dashboard
```

| Dịch vụ | Địa chỉ trên máy chạy |
| --- | --- |
| SOC Dashboard | http://localhost:3000/#overview |
| TechStore | http://localhost:8083/ |
| Sự kiện mô phỏng | http://localhost:8081/ |
| AI Engine | http://localhost:8000/docs |

Một bộ cài mới tự tạo checkpoint khi trạng thái thu log còn trống. Đợi Dashboard báo **Bộ thu log đang chạy**. Nếu bộ thu log báo lỗi, kiểm tra bằng `docker compose -f docker-compose.yml -f compose.demo.yml logs --tail 30 log_pipeline`.

Lỗi `SOURCE_MISMATCH` do Docker Desktop đổi device ID của ổ log có cơ chế khôi phục có kiểm chứng trong bản demo. Xem [điều kiện và hướng dẫn khôi phục](docs/PIPELINE_RECOVERY.md). Không xóa checkpoint hoặc volume để xử lý lỗi này.

Gemini và email cần cấu hình riêng trong `.env`. Phân loại cục bộ và demo dùng được với cấu hình mẫu sau khi thay mật khẩu. Nếu chuyển một bản cài đã có dữ liệu, giữ nguyên cấu hình volume, tệp log và checkpoint của nó.

## Mã nguồn

| Thư mục | Phần xử lý |
| --- | --- |
| `1_decoy_web` | TechStore và ghi log |
| `2_log_pipeline` | Đọc log, checkpoint, phân loại và lưu dữ liệu |
| `3_ai_engine` | FastAPI, mô hình, Gemini và nguồn Website |
| `4_database` | Lược đồ MySQL |
| `5_frontend_dashboard` | Giao diện SOC React |
| `desktop` | Ứng dụng Windows và bước tự bật Docker |
| `6_security_pentest` | Console và các mẫu yêu cầu giới hạn cho web bẫy trong lab; bật riêng theo [hướng dẫn](6_security_pentest/README.md) |

Sau khi sửa mã nguồn, chạy lại lệnh Compose cho dịch vụ đã đổi rồi nhấn **Ctrl+R** trong ứng dụng. Xem [đóng gói Windows](desktop/README.md), [kết nối nguồn Website](docs/FRONTEND_GUIDE.md#5-kết-nối-access-log-theo-website) và [kịch bản bảo vệ](docs/CAPSTONE_DEMO.md).

## Đưa web bẫy lên Internet

Xem [kiến trúc và cấu hình máy chủ/SSH](docs/REMOTE_DEPLOYMENT.md). Bản server
đặt web bẫy cùng pipeline/AI trên VPS, tách DB mồi khỏi dữ liệu SOC, chỉ công
khai TechStore qua HTTPS. App Windows 1.3.0 có chế độ SSH để xem Dashboard và
mô phỏng trên VPS. Cấu hình server là chuẩn bị triển khai; cần nghiệm thu với
VPS, tên miền và khóa SSH thật trước khi kết luận hệ thống hoạt động qua Internet.
