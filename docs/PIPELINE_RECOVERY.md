# Khôi phục bộ thu log sau khi Docker Desktop gắn lại ổ đĩa

Docker Desktop có thể đổi `st_dev` khi gắn lại thư mục log Windows sau khi khởi động. Checkpoint lưu cả device ID và inode, vì vậy watcher dừng với `SOURCE_MISMATCH` ngay cả khi vẫn là cùng file. Kiểm tra nghiêm của watcher được giữ nguyên.

## Khôi phục trong bản demo

`compose.demo.yml` bật `PIPELINE_RECOVER_REMOUNT=1`. Trước khi chạy watcher, `source_recovery.py` giữ cả khóa watcher và consumer rồi kiểm tra:

- Chỉ device ID thay đổi; inode và đường dẫn tuyệt đối phải giữ nguyên.
- SHA-256 của toàn bộ phần log đã commit và ranh giới xuống dòng LF phải khớp; không chấp nhận file bị cắt hoặc thay nội dung.
- Inbox phải phủ liên tục từ mốc bootstrap được xác nhận đến checkpoint, không thiếu, chồng lấn hoặc vượt offset. Raw bytes, hash, tên file và ingestion key phải khớp.
- Inbox và consumer sidecar phải có đúng cùng tập key, tất cả là `PROCESSED`. Có retry, rejected, trạng thái hỏng hoặc khóa đang được tiến trình khác giữ thì dừng.
- Lưu và đồng bộ bản sao checkpoint vào `/run/soc-health/recovery` trước khi cập nhật checkpoint chính. Thư mục này nằm trong volume health riêng, ngoài cây state được watcher kiểm tra.

Khôi phục giữ nguyên offset, prefix hash, Inbox, sidecar và key trong MySQL; chỉ cập nhật identity của checkpoint và bỏ `last_ingestion_key` cũ vì key đó gắn với identity trước. Watcher đọc tiếp từ offset cũ, không đọc lại lịch sử. Khi chưa có log mới, trạng thái vẫn `running` nhưng `last_ingested_at` có thể là `null`.

Chế độ này chỉ bật trong cấu hình demo. Cấu hình cơ sở không tự khôi phục. Đổi inode, xoay log, thay đường dẫn hoặc lỗi dữ liệu cần được kiểm tra riêng; cơ chế này không tự xử lý các trường hợp đó.

## Kiểm tra thủ công

Giữ nguyên `.env`, file log và các volume. Nếu có `compose.local.yml`, thêm `-f compose.local.yml` vào các lệnh sau để dùng đúng volume của bản cài.

```powershell
docker compose -f docker-compose.yml -f compose.demo.yml stop log_pipeline
docker compose -f docker-compose.yml -f compose.demo.yml run --rm --no-deps log_pipeline python source_recovery.py
```

Lệnh không có `--apply` chỉ kiểm tra và báo identity/offset/số sự kiện đã xác minh; có lấy khóa nhưng không sửa checkpoint hay tạo backup. Để áp dụng sau khi kiểm tra đạt:

```powershell
docker compose -f docker-compose.yml -f compose.demo.yml run --rm --no-deps log_pipeline python source_recovery.py --apply
docker compose -f docker-compose.yml -f compose.demo.yml up -d --no-deps log_pipeline
```

Không xóa checkpoint, Inbox, sidecar, file log hoặc volume để bỏ qua lỗi. Bản sao khôi phục được giữ để kiểm tra, không tự rollback checkpoint khi watcher đã đọc thêm dữ liệu.

## Bản cài đã bootstrap từ cuối file

Mặc định mốc bắt đầu là byte `0`. Bản cài cũ đã dùng `from-end` phải cấu hình rõ `PIPELINE_RECOVERY_START_OFFSET` theo mốc ban đầu đã kiểm tra. Không tự suy mốc này từ một file Inbox bị thiếu và không tăng mốc để bỏ qua lỗi. Có thể dùng `--start-offset` cho lệnh thủ công.

Bản local được kiểm tra ngày 06/12/2026 có Inbox bắt đầu tại byte `5335`; cấu hình riêng được lưu trong `compose.local.yml` của máy, không áp mốc này cho bản cài mới. Đã xác minh SHA-256 toàn bộ prefix đến byte `85086` cùng 211 sự kiện đã xử lý trước khi khôi phục. Lượt truy cập bình thường sau khôi phục được lưu thành sự kiện `#212`, nhóm `ACCESS`, tổng tăng từ 211 lên 212. Đây là kiểm tra thu log và lưu dữ liệu, không phải kiểm tra gửi email.

Theo yêu cầu kiểm thử email tiếp theo, đã gửi một mẫu SQLi vào TechStore local với mã `CAPSTONE_EMAIL_20261206_165924`. Sự kiện `#215` được phân loại `SQLi`, `CLASSIFIED`, rủi ro `9/10`, nguồn `Local_ML`. Đối chiếu hộp thư nhận bằng IMAP ở chế độ chỉ đọc xác nhận một email trong `INBOX`, đúng mã mẫu/loại/rủi ro, nhận lúc 16:59:29 (UTC+7) ngày 06/12/2026. Đây là một lần thử thành công; cơ chế SMTP hiện tại vẫn gửi trước commit cơ sở dữ liệu, chưa có outbox hay bảo đảm gửi đúng một lần khi lỗi/retry.
