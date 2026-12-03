# Kết nối SOC với web bẫy trên Internet

## Mục tiêu và phạm vi

Luồng chính của đồ án là TechStore ghi log HTTP có cấu trúc, pipeline đọc log,
lõi AI phân loại, MySQL lưu kết quả và SOC Dashboard hiển thị. Mục Website là
nguồn access log bổ sung. Trang Mô phỏng tạo fixture qua `/soc/demo`, không gửi
yêu cầu tấn công tới TechStore và không dùng làm bằng chứng kiểm thử thu log.

Thành phần AI gồm luật nhận diện, Random Forest local và Gemini tùy chọn.
Kết quả thử trên tập dữ liệu không phải cam kết độ chính xác trên Internet.
Bản local có luồng hoạt động đã kiểm chứng, nhưng chưa phải một dịch vụ vận
hành Internet hoàn chỉnh. Triển khai cần kiểm tra TLS, quyền quản trị, dung lượng
log, sao lưu, hạn mức email/Gemini và hành vi khi dịch vụ/mạng bị gián đoạn.

## Kiến trúc dùng cho bản triển khai này

Đặt web bẫy, pipeline, AI Engine, MySQL và máy chủ giao diện trên cùng một VPS
riêng cho đồ án. App Windows kết nối tới phần quản trị của VPS qua OpenSSH.

```mermaid
flowchart LR
    Visitor[Người truy cập Internet] -->|HTTPS| Edge[Caddy]
    Edge --> Trap[TechStore]
    Trap --> Logs[access.log JSONL trên VPS]
    Logs --> Collector[Log Pipeline]
    Collector --> Engine[AI Engine]
    Engine --> Collector
    Collector --> Store[(MySQL SOC)]
    Engine --> Store
    Trap --> Bait[(MySQL mồi riêng)]
    App[App Windows] -->|Đường hầm SSH| Web[SOC Dashboard trên VPS]
    App -->|Đường hầm SSH| Engine
    Demo[Trang mô phỏng] -->|Qua SSH, tạo fixture| Engine
```

Dashboard đọc API, không đọc HTML của TechStore để lấy log. Đổi link mở TechStore
không tự chuyển log sang máy khác. Docker vẫn dùng tên dịch vụ `ai_engine`,
`database`, `decoy_web` bên trong VPS; người truy cập dùng tên miền HTTPS bên ngoài.

`localhost` trong app là máy Windows. Đường hầm ánh xạ các cổng localhost đó tới
localhost của VPS, nên API tiếp tục nhận Origin Dashboard được phép. Không cần
mở API quản trị hoặc MySQL trực tiếp ra Internet. Chưa hỗ trợ công khai Dashboard
HTTPS như một cổng quản trị nhiều người dùng có đăng nhập và phân quyền.

## Chuẩn bị VPS

1. Có Linux VPS riêng, Docker Engine + Compose hỗ trợ `!override`, tên miền thật
   trỏ DNS về VPS và SSH dùng khóa. Không dùng máy chủ chứa dữ liệu khách hàng.
2. Chuyển mã nguồn cùng đúng model release lên VPS, chuẩn bị `.env` tại VPS.
   Dùng các volume/log/checkpoint mới cho một bản cài mới. Nếu cần chuyển lịch sử,
   sao lưu và di chuyển MySQL, log, checkpoint/Inbox đồng bộ; không chỉ copy `.env`.
3. Thêm các biến trong `deploy/server.env.example` vào `.env` của VPS. Thay tên
   miền và hai mật khẩu DB mồi bằng giá trị riêng. Giữ mật khẩu SOC, Gmail và
   Gemini trong `.env` trên VPS, không đưa vào cấu hình app hay Git.
4. Chỉ công khai web bẫy ở 80/443; giới hạn SSH cho người quản trị. Cổng
   3000/8000/8081/8083 vẫn bind `127.0.0.1`, MySQL không publish cổng.

Chạy trên VPS, từ thư mục repository:

```sh
docker compose -f docker-compose.yml -f compose.demo.yml -f compose.server.yml \
  up -d --build database decoy_database decoy_web ai_engine log_pipeline frontend_dashboard
```

Kiểm tra các dịch vụ private trước khi bật HTTPS:

```sh
curl --fail http://127.0.0.1:8000/stats
curl --fail http://127.0.0.1:8000/soc/pipeline-status
```

Khi DNS và firewall đã sẵn sàng, bật proxy HTTPS:

```sh
docker compose -f docker-compose.yml -f compose.demo.yml -f compose.server.yml \
  --profile public-edge up -d public_edge
```

Caddy phục vụ tên miền `DECOY_DOMAIN`, cấp và gia hạn chứng chỉ khi DNS/cổng đáp
ứng điều kiện. Nó chỉ chuyển tiếp tới web bẫy. Cấu hình Apache chỉ tin header IP
từ proxy có IP `172.30.231.2` trong mạng bẫy. Nếu subnet `172.30.231.0/24` trùng
mạng có sẵn, đổi đồng thời subnet/IP trong Compose và `deploy/decoy-remoteip.conf`.
Không publish cổng 8083 để bỏ qua proxy.

`compose.server.yml` dùng MySQL mồi `techstore_decoy` riêng. Các truy vấn mồi
không dùng tài khoản hoặc bảng log SOC. Pipeline vẫn đọc cùng mount log ở chế
độ read-only và ghi kết quả vào MySQL SOC. Phân đoạn mạng/DB này giảm phạm vi
ảnh hưởng; nó chưa thay thế một đánh giá an toàn cho hệ thống công khai.

## Chuẩn bị app Windows

App từ phiên bản 1.3.0 hỗ trợ hai chế độ. Không có `soc-connection.json` thì app
tiếp tục tự bật Docker local. Chế độ `ssh` kết nối VPS và không bật Docker local.

Trên Windows, cấu hình `%USERPROFILE%\.ssh\config` bằng thông tin thật:

```sshconfig
Host aihoneypot-vps
    HostName DIA_CHI_IP_HOAC_TEN_MIEN_VPS
    User TAI_KHOAN_SSH
    IdentityFile ~/.ssh/id_ed25519
```

Chạy lần đầu trong PowerShell, đối chiếu fingerprint máy chủ rồi xác nhận đăng
nhập. Khóa cần được ssh-agent nạp sẵn hoặc dùng được ở chế độ không tương tác:

```powershell
ssh aihoneypot-vps
```

Thoát SSH sau khi kiểm tra. App luôn bật `StrictHostKeyChecking=yes` và
`BatchMode=yes`; không tự chấp nhận máy chủ lạ hay hỏi mật khẩu trong nền.

Sao chép `soc-connection.example.json` thành `soc-connection.json` bên cạnh
`AIHoneypot SOC Dashboard.exe`, rồi điền cấu hình:

```json
{
  "mode": "ssh",
  "sshHost": "aihoneypot-vps",
  "label": "Capstone VPS",
  "decoyUrl": "https://trap.example.vn/"
}
```

Khi chạy bằng `npm start`, đặt tệp trong thư mục `desktop/`. Cấu hình không chứa
mật khẩu SSH, API key hay mật khẩu Gmail. Nếu dùng SSH port khác, khai báo `Port`
trong cấu hình OpenSSH.

App mở bốn forward chỉ trên loopback:

| Địa chỉ app truy cập | Đích trên VPS |
| --- | --- |
| `http://localhost:3000/` | Dashboard `127.0.0.1:3000` |
| `http://localhost:8000/` | FastAPI `127.0.0.1:8000` |
| `http://localhost:8081/` | Trang mô phỏng `127.0.0.1:8081` |
| `http://localhost:8083/` | TechStore private `127.0.0.1:8083` |

Trước khi chuyển từ local sang SSH, đóng app rồi dừng riêng năm container SOC
local đang chiếm các cổng trên (không xóa volume):

```powershell
docker stop honeypot_dashboard honeypot_ai_engine honeypot_log_pipeline honeypot_decoy_web honeypot_db
```

Mở app mới. Tên môi trường hiện trong tiêu đề cửa sổ. Nếu cổng bận, SSH lỗi hoặc
API chưa phản hồi, app báo lỗi và không rơi về dữ liệu local. Ctrl+R kết nối lại;
đóng app sẽ đóng SSH do app mở, còn các dịch vụ trên VPS tiếp tục chạy.

Muốn trở về bản local, đổi `mode` thành `local` hoặc bỏ tệp cấu hình riêng rồi
mở lại app. Link TechStore trong giao diện web lấy từ `REACT_APP_DECOY_URL` ở
`.env` của máy chủ. Các biến `REACT_APP_*` được đóng vào React khi build; sau khi
đổi chúng, build lại `frontend_dashboard`. Tệp cấu hình app chỉ cần khởi động lại
app hoặc Ctrl+R.

## Mô phỏng và kiểm tra luồng thật

Trang 8081 gọi `/soc/demo` của API đi qua cùng SSH tunnel. Nó tạo fixture trên
VPS; không có một URL đích tấn công TechStore để đổi. Không dùng bộ đếm mô phỏng
làm số liệu tấn công đã nhận từ mạng Internet. Công cụ pentest cũ ở
`6_security_pentest/` là nhóm riêng, không được bật bởi bản server này.

Để nghiệm thu thu log thực, dùng một request thử được phép tới đúng tên miền
TechStore của mình, đối chiếu mã thử trong access log trên VPS, bản ghi MySQL,
Nhật ký bảo mật trên Dashboard và email khi đạt ngưỡng. Kiểm tra riêng request
bình thường, không có Gemini, email lỗi, khởi động lại pipeline và ngắt SSH.

## Nếu chỉ đưa PHP web bẫy lên hosting

Mount log hiện tại không tự chia sẻ qua Internet. Giữ pipeline ở máy Windows
trong khi chỉ chuyển PHP lên hosting sẽ làm luồng TechStore mất nguồn log.
Khi tách máy cần bộ gửi JSONL có xác thực, hàng đợi/checkpoint và chống trùng,
hoặc đường vận chuyển log bền vững tương đương. Mục Website hiện nhận access
log theo luồng riêng, chưa thay thế luồng JSONL/MySQL/email của TechStore.

## Bằng chứng và giới hạn kiểm tra

Bản thay đổi có kiểm thử cấu hình URL frontend, chế độ app, SSH loopback/khóa
máy chủ và chặn cổng trùng; Compose server được kiểm tra hợp lệ. Chưa có VPS,
DNS và khóa SSH của người dùng để xác nhận TLS/SSH/nhận log qua Internet thực.
Email chưa có outbox/thử lại/hạn chế tần suất; cần bổ sung trước khi để lưu lượng
công khai không kiểm soát tạo cảnh báo. Theo dõi dung lượng log/checkpoint và
sao lưu dữ liệu khi vận hành.

Tài liệu nền: [Docker networking](https://docs.docker.com/compose/how-tos/networking/),
[Docker port publishing](https://docs.docker.com/engine/network/port-publishing/),
[OpenSSH forwarding](https://man.openbsd.org/ssh),
[Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).
