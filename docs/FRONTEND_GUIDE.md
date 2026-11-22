# Hướng dẫn cho người làm giao diện

Tài liệu này mô tả cách chạy hệ thống và dữ liệu mà giao diện có thể lấy từ API.

## 1. Chạy hệ thống

```powershell
git clone https://github.com/chinh-nguyen1/AIHoneypot.git
cd AIHoneypot
git checkout wip/pipeline-hardening-20261105
Copy-Item .env.example .env
# Mở .env và ĐỔI các mật khẩu giữ chỗ (MYSQL_ROOT_PASSWORD, MYSQL_PASSWORD, ...) TRƯỚC lần chạy đầu tiên
docker compose up -d --build
```

Lưu ý quan trọng: MySQL khởi tạo cơ sở dữ liệu bằng mật khẩu của lần chạy đầu tiên. Đổi mật khẩu trong `.env` sau đó sẽ không có tác dụng nếu không xóa volume (`docker compose down -v`, lệnh này xóa toàn bộ dữ liệu).

Dashboard sẽ trống cho đến khi có lưu lượng. Để tạo dữ liệu thử, mở Attacker Console (cổng 8081) và bấm các nút Pentest Agent, hoặc gửi request tới trang mồi (cổng 8080).

| Dịch vụ | Cổng trên máy |
|---|---|
| Dashboard (React, build bằng nginx) | 3000 |
| Decoy web (trang mồi PHP) | 8080 |
| Attacker console | 8081 |
| Pentest agent | 8082 |
| AI engine (API) | 8000 |
| MySQL | 3306 |

Mã giao diện nằm ở `5_frontend_dashboard/`. API cho phép mọi nguồn gốc (CORS mở), nên có thể gọi trực tiếp từ giao diện chạy ở cổng khác.

## 2. API (http://localhost:8000)

### GET /logs/live
Trả về mảng JSON gồm tối đa 10 sự kiện mới nhất, mới nhất ở đầu.

| Trường | Kiểu | Ghi chú |
|---|---|---|
| id | string | Mã log (là chuỗi, ví dụ "88") |
| created_at | string | Thời điểm ghi log, định dạng ISO, không có múi giờ |
| client_ip | string | Trong bản demo là IP mạng nội bộ Docker (172.20.x.x) |
| http_method | string | GET hoặc POST |
| request_uri | string | Đường dẫn bị gọi, ví dụ /search.php |
| classification_status | string | CLASSIFIED hoặc UNCLASSIFIED |
| attack_type | string hoặc null | SQLi, XSS, CmdI, PathTraversal; null khi UNCLASSIFIED |
| confidence_score | số hoặc null | 0 đến 1; null khi UNCLASSIFIED |
| risk_score | số nguyên hoặc null | 1 đến 10; null khi UNCLASSIFIED |
| recommendation | string hoặc null | Văn bản thuần, xem mục 3 |
| ai_source | string hoặc null | Local_ML hoặc Cloud_Gemini_LLM |

Ví dụ một dòng:

```json
{
  "id": "88",
  "created_at": "2026-11-22T05:59:37",
  "client_ip": "172.20.0.5",
  "http_method": "GET",
  "request_uri": "/product_detail.php",
  "attack_type": "PathTraversal",
  "confidence_score": 1.0,
  "risk_score": 7,
  "classification_status": "CLASSIFIED",
  "recommendation": "Signature rule pt_dotdot. Canonicalize paths and restrict file access to an allow-listed directory.",
  "ai_source": "Local_ML"
}
```

### GET /stats
```json
{
  "total_logs": 78,
  "classified_count": 9,
  "unclassified_count": 69,
  "attack_counts": { "PathTraversal": 4, "XSS": 3, "CmdI": 1, "SQLi": 1 },
  "sqli_count": 1,
  "xss_count": 3,
  "normal_count": 0,
  "cmdi_count": 1,
  "pathtraversal_count": 4,
  "unique_ips": 5
}
```

### POST /analyze
Dùng để thử phân loại trực tiếp một payload (pipeline cũng gọi endpoint này).

Yêu cầu: `{"payload": "<chuỗi JSON dạng {\"query_params\":{...},\"body_params\":{...}}>"}`

Phản hồi: `source`, `classification_status` (CLASSIFIED hoặc NEEDS_REVIEW), `attack_type`, `confidence`, `risk_score`, `reason` (chỉ có khi NEEDS_REVIEW: LOW_CONFIDENCE, MODEL_UNAVAILABLE hoặc INFERENCE_ERROR), `recommendation`.

## 3. Ý nghĩa dữ liệu

- **UNCLASSIFIED (chưa phân loại)** nghĩa là hệ thống chưa đủ chắc chắn hoặc chưa có kết quả. Điều này KHÔNG có nghĩa là an toàn. Lưu lượng bình thường hiện cũng thường nằm ở trạng thái này, nên `normal_count` thường bằng 0.
- **risk_score** cố định theo loại tấn công: SQLi 9, XSS 8, CmdI 10, PathTraversal 7.
- **confidence_score**: với `recommendation` bắt đầu bằng "Signature rule" thì giá trị 1.0 chỉ là khớp mẫu luật, không phải xác suất. Với mô hình ML là xác suất. Với Gemini là con số do Gemini tự báo cáo, chưa hiệu chỉnh.
- **ai_source**: `Local_ML` (luật hoặc mô hình cục bộ) hoặc `Cloud_Gemini_LLM` (khi tính năng Gemini được bật).
- **recommendation** có dạng "Signature rule <mã luật>. <hướng xử lý>" hoặc "Escalated to Gemini. <hướng xử lý>". Hiển thị như văn bản thuần, KHÔNG chèn vào HTML bằng `innerHTML`.
- Nên làm mới dữ liệu định kỳ (khoảng 3 đến 5 giây) bằng cách gọi lại `/logs/live` và `/stats`.
## 4. Bật Gemini (tùy chọn, mặc định tắt)

Khi luật và mô hình cục bộ không phân loại được một payload trông đáng ngờ, hệ thống có thể hỏi Gemini. Gemini chỉ được nâng payload đó lên thành một loại tấn công (độ tin cậy từ 0.85 trở lên). Nó không bao giờ gán nhãn Normal, và không có văn bản tự do nào của Gemini đi vào kết quả.

Thêm các dòng sau vào `.env`:

    GEMINI_API_KEY=<khóa từ Google AI Studio>
    GEMINI_MODEL=<ID model>
    AI_LLM_ESCALATION=1
    AI_API_TIMEOUT_SECONDS=12

Tùy chọn: `AI_LLM_MAX_PER_MINUTE` (mặc định 5), `AI_LLM_MAX_PER_DAY` (mặc định 200), `AI_LLM_TIMEOUT_SECONDS` (mặc định 8). Sau đó chạy `docker compose up -d --build ai_engine` rồi `docker compose up -d --force-recreate log_pipeline`.

Lưu ý:
- Khóa chỉ để trong `.env` (file này không được commit).
- Các payload đáng ngờ được gửi tới Google. Với gói miễn phí, dữ liệu có thể được Google dùng để cải thiện sản phẩm.
- Tên model đổi thường xuyên, hãy lấy ID đúng từ AI Studio. Trong lần thử của chủ dự án (tháng 11/2026), model dòng "flash-lite" chạy ổn và nhanh, còn các model flash lớn thường quá tải hoặc chậm ở gói miễn phí.
- Kết quả từ Gemini có `ai_source = "Cloud_Gemini_LLM"` và `recommendation` bắt đầu bằng "Escalated to Gemini.".