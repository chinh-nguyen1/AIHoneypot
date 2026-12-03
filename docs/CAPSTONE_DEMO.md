# Kịch bản bảo vệ Capstone 1

## Trình bày kiến trúc

```mermaid
flowchart LR
    T[TechStore] --> L[Nhật ký truy cập]
    L --> P[Log Pipeline và checkpoint]
    P --> A[AI Engine]
    A --> P
    P --> D[(MySQL)]
    D --> S[SOC Dashboard]
    W[Access log website] --> A
    A --> F[(Nhật ký theo website)]
    F --> S
    M[Sự kiện mô phỏng] --> S
```

Giải thích đường đi của một yêu cầu bình thường từ TechStore đến nhật ký. Pipeline chỉ chuyển các yêu cầu có tín hiệu phù hợp sang phân tích, lưu kết quả và theo dõi vị trí đã xử lý. AI Engine ưu tiên luật nhận diện và dùng mô hình cục bộ cho tín hiệu cần phân loại. Gemini là tùy chọn cho sự kiện đáng ngờ và cho Trợ lý SOC khi đã cấu hình. Nhật ký Website có nguồn riêng, cách lưu riêng và được phân tích cục bộ.

## Mở demo theo thứ tự

1. Mở Dashboard và chỉ ra trạng thái API, trạng thái bộ thu log và thời điểm nhận log. Mở TechStore và truy cập một sản phẩm, sau đó xem mục **Lượt truy cập**.
2. Mở mục **Mô phỏng** và chọn một sự kiện mẫu đã có. Chỉ ra nhãn, điểm rủi ro, khuyến nghị và nút **Hỏi Gemini**. Mẫu ở đây là dữ liệu dựng sẵn để minh họa giao diện.
3. Mở **Website** và chọn một nguồn đã nhập access log. Đổi bộ lọc giữa sự kiện bảo mật, cần xem xét và truy cập bình thường. Nếu cần minh họa nhận log tự động, chuẩn bị bộ gửi và kết nối bảo mật trước buổi bảo vệ.
4. Cho giảng viên xem bảng đánh giá mô hình và ma trận nhầm lẫn trong bản phát hành. Nêu rõ đặc điểm và giới hạn của tập test.

## Kết quả AI

Bản phát hành `20261120-curated3-py312` dùng 895 mẫu validation và 890 mẫu test cho 5 lớp Normal, SQLi, XSS, CmdI và PathTraversal.

| Mô hình | Macro F1 validation | Macro F1 test |
| --- | ---: | ---: |
| Baseline đang chạy | 98,64% | 98,75% |
| Alternative | 90,85% | 92,33% |

### Baseline trên tập test

| Lớp | Precision | Recall | F1 | Số mẫu |
| --- | ---: | ---: | ---: | ---: |
| Normal | 95,26% | 100,00% | 97,57% | 241 |
| SQLi | 100,00% | 98,01% | 99,00% | 151 |
| XSS | 100,00% | 100,00% | 100,00% | 151 |
| CmdI | 100,00% | 98,47% | 99,23% | 196 |
| PathTraversal | 100,00% | 96,03% | 97,97% | 151 |

Các chỉ số đo mô hình trên bộ dữ liệu đã chuẩn bị. Khi báo cáo về log website thật, đánh giá riêng tỷ lệ cảnh báo nhầm, sự kiện bỏ sót và thời gian xử lý. [Metadata và ma trận nhầm lẫn](../3_ai_engine/artifacts/releases/20261120-curated3-py312/metadata.json)

## Phạm vi

Bản trình diễn theo dõi và hỗ trợ xử lý sự kiện. Việc chặn yêu cầu trực tiếp trên website thật cần WAF hoặc reverse proxy riêng. Giữ bản demo chạy local và lưu thông tin xác thực trong `.env`.
