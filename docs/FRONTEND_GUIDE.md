# Hướng dẫn cho người làm giao diện

Tài liệu này mô tả cách chạy hệ thống và dữ liệu mà giao diện có thể lấy từ API.

## Ngôn ngữ Dashboard: Tiếng Việt / English

- Chọn **Ngôn ngữ / Language** ở menu bên trái. Dashboard đổi nhãn, bộ lọc, bảng, thông báo lỗi, chi tiết và hướng dẫn xử lý ngay tại trang; các bộ lọc và dữ liệu đang xem được giữ lại.
- Tiếng Việt là mặc định. Lựa chọn được lưu tại `localStorage` với khóa `aihoneypot.soc.language.v1`, dùng lại sau khi tải lại/mở app. Nếu trình duyệt chặn lưu trữ, vẫn chuyển được trong phiên hiện tại.
- Bản web và app Windows dùng cùng Dashboard. Cổng mô phỏng 8081 cũng có bộ chọn, nhưng mỗi cổng có `localStorage` riêng theo quy tắc của trình duyệt.
- Trợ lý gửi `language: "vi"` hoặc `"en"` qua `POST /soc/chat`; server chỉ chấp nhận hai giá trị này, mặc định `vi` cho client cũ. Gemini được yêu cầu trả lời bằng ngôn ngữ đã chọn. Hướng dẫn có sẵn cũng hỗ trợ câu hỏi Việt/Anh khi Gemini không khả dụng.
- Mã sự kiện, nhãn phân loại chuẩn (SQLi/XSS/CmdI/PathTraversal/Normal), URI, payload, tên website do người dùng nhập, nhận xét gốc từ bộ phân tích và câu trả lời Gemini đã nhận được giữ nguyên. Chuyển ngôn ngữ không sửa log, rủi ro hoặc dữ liệu huấn luyện.

Các bản dịch nằm trong `5_frontend_dashboard/src/i18n/`. `messages.json` chứa nhãn chung và `demoMessages.json` chứa tên/hướng dẫn của 12 biến thể mô phỏng. Khi thêm nội dung giao diện, dùng `translate`/`useI18n` và thêm bản dịch tương ứng; không dịch trực tiếp bằng cách sửa DOM.

Trợ lý SOC phân biệt lỗi kết nối API của app, lỗi mạng từ server tới Gemini, lỗi cấu hình/quota, Gemini tạm bận, câu trả lời rỗng, bị chặn hoặc bị cắt do giới hạn đầu ra. Khi lỗi, câu trả lời dự phòng vẫn ghi rõ **Hướng dẫn có sẵn**, không gắn nhãn Gemini. Server thử lại tối đa một lần với lỗi mạng hoặc HTTP 500/502/503/504 trong ngân sách chờ 22 giây; mỗi lần gọi được tính vào giới hạn trợ lý. Không tự thử lại khi sai cấu hình, hết quota, timeout hoặc đầu ra không dùng được. Log chẩn đoán chỉ ghi loại lỗi/mã HTTP; không ghi key, câu hỏi, ngữ cảnh hay toàn bộ phản hồi từ nhà cung cấp. Dữ liệu sự kiện đã thu thập gửi `simulation: false`; fixture mô phỏng gửi `true`.

Tham khảo chiến lược retry của [Gemini API](https://ai.google.dev/gemini-api/docs/troubleshooting#retry-strategy). Cơ chế này giảm lỗi tạm thời, không bảo đảm nhà cung cấp luôn sẵn sàng.

Để cập nhật cả giao diện và ngôn ngữ trả lời SOC trên máy đang chạy:

```powershell
docker compose -f docker-compose.yml -f compose.demo.yml build frontend_dashboard ai_engine
docker compose -f docker-compose.yml -f compose.demo.yml up -d --no-deps frontend_dashboard ai_engine
```

Nếu máy có `compose.local.yml`, thêm `-f compose.local.yml` như cấu hình hiện tại. Giữ nguyên `.env` và các volume dữ liệu. Với đường dẫn Windows chứa `!`, dùng bản build Docker (đường dẫn bên trong `/app`), vì Webpack của react-scripts từ chối ký tự này trong đường dẫn build trên host. App Windows tải giao diện từ Docker; cập nhật ngôn ngữ không yêu cầu thay file `.exe`.

## 1. Chạy hệ thống

Dùng cấu hình và các địa chỉ trong [README](../README.md#chạy-bản-demo). Mã React nằm trong `5_frontend_dashboard/`. Mục Website dùng Dashboard local tại cổng 3000. Dữ liệu mô phỏng mở trên cổng 8081.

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

- **UNCLASSIFIED (chưa phân loại)** nghĩa là hệ thống chưa đủ chắc chắn hoặc chưa có kết quả. Điều này KHÔNG có nghĩa là an toàn. Dùng mục Lượt truy cập để xem yêu cầu đã được hệ thống ghi nhận là truy cập thông thường.
- **risk_score** cố định theo loại tấn công: SQLi 9, XSS 8, CmdI 10, PathTraversal 7.
- **Email cảnh báo** trong luồng thu log TechStore: sự kiện đã `CLASSIFIED` và có rủi ro từ 8/10 trở lên **hoặc** có nhãn `PathTraversal`. Path Traversal vẫn giữ điểm 7/10 và cũng gửi email. Lượt truy cập bình thường/`NEEDS_REVIEW` không đủ điều kiện; fixture mô phỏng và luồng Website riêng không gửi qua pipeline này. Bản cập nhật chỉ áp dụng khi xử lý sự kiện mới, không gửi lại email cho lịch sử đã xử lý.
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

## 5. Kết nối access log theo website

Trong SOC Dashboard, mở **Website**, nhập tên hiển thị và tên miền, rồi chọn **Thêm website**. Chọn nguồn trong **Website đang xem**. Dashboard có bộ lọc sự kiện bảo mật, cần xem xét và truy cập bình thường riêng cho nguồn đó. Nhật ký TechStore và mô phỏng tiếp tục hiển thị ở các mục hiện có.

- **Nhập tệp**. Chọn tệp access log UTF-8 theo định dạng Common hoặc Combined của Nginx hay Apache. Mỗi lô tối đa 512 KB và 1.000 dòng. Chia tệp lớn thành các phần không trùng nhau. App nhận lại cùng một lô mà không cộng thêm số sự kiện.
- **Nhận log tự động**. Trong **Kết nối bộ gửi log**, sao chép endpoint và khóa của website. Bộ gửi thực hiện `POST` với `Content-Type: text/plain`, header `Authorization: Bearer <khóa>` và nội dung là các dòng access log. Dùng một khóa cho đúng website. Nếu tạo khóa mới, cập nhật cấu hình bộ gửi.
- **Máy chủ từ xa**. Cổng 8000 trong cấu hình local chỉ nhận kết nối trên máy chạy SOC. Nếu gửi qua mạng, dùng VPN hoặc proxy HTTPS chỉ chuyển tiếp `POST /soc/websites/<id>/logs`. Các đường dẫn quản trị và xem nhật ký dùng trên dashboard local. Đặt giới hạn tốc độ và kích thước lô ở proxy.

Log của website được phân tích cục bộ. Hệ thống lưu thời điểm, IP nguồn, phương thức, đường dẫn, mã HTTP và kết quả phân loại trong `websites.sqlite3` trên volume `soc_demo_state`. Query, referrer và user agent được bỏ khi lưu. Chỉ nhập log của website bạn có quyền quản lý và chuẩn bị log không chứa bí mật trong đường dẫn.
