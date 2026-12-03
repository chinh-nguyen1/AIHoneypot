"""Defensive recommendations for the fixed SOC demo variants."""

PROFILES = {
    "SQLi": {
        "error": ("Lộ thông tin qua lỗi cơ sở dữ liệu", (
            ("Đối chiếu lỗi ứng dụng và cơ sở dữ liệu", "So khớp mã yêu cầu và thời điểm để xác định thông báo nào đã xuất hiện ở phía người dùng."),
            ("Ẩn lỗi chi tiết và tham số hóa", "Trả thông báo lỗi chung cho người dùng, giữ chi tiết trong log nội bộ và dùng truy vấn tham số hóa cho các giá trị đầu vào."),
            ("Kiểm tra lỗi sau khi vá", "Xác nhận phản hồi lỗi không chứa tên bảng, truy vấn hoặc dấu vết ngăn xếp. Yêu cầu hợp lệ vẫn phải hoạt động."),
        )),
        "boolean": ("Phản hồi thay đổi theo điều kiện đúng/sai", (
            ("Loại trừ khác biệt hợp lệ", "Đối chiếu mã trạng thái, kích thước phản hồi và log truy vấn cho cùng chức năng. Kiểm tra quyền người dùng và bộ nhớ đệm trước khi kết luận."),
            ("Cố định cấu trúc câu truy vấn", "Ràng buộc giá trị đầu vào bằng tham số. Với các phần cấu trúc như cột sắp xếp, ánh xạ từ danh sách lựa chọn cố định."),
            ("Xác nhận dữ liệu ngoài dự kiến không bị trả về", "Kiểm thử đầu vào không hợp lệ bằng dữ liệu mẫu và kiểm tra lại các bộ lọc hợp lệ."),
        )),
        "timing": ("Độ trễ truy vấn bất thường", (
            ("So sánh với độ trễ thông thường", "Đối chiếu thời gian xử lý của tuyến ứng dụng với log truy vấn chậm, tải cơ sở dữ liệu và tình trạng chờ khóa."),
            ("Tham số hóa và đặt ngưỡng thực thi", "Sửa cách ghép truy vấn và đặt giới hạn thời gian truy vấn phù hợp với chức năng."),
            ("Theo dõi sau khi triển khai", "So sánh độ trễ và tỷ lệ hết thời gian chờ trên cùng chức năng để xác nhận bản vá không làm chậm yêu cầu hợp lệ."),
        )),
    },
    "XSS": {
        "reflected": ("XSS phản chiếu", (
            ("Tìm vị trí phản hồi hiển thị đầu vào", "Rà soát mẫu giao diện trả dữ liệu trực tiếp từ yêu cầu và xác định ngữ cảnh hiển thị."),
            ("Mã hóa đầu ra theo ngữ cảnh", "Dùng cơ chế escaping của mẫu giao diện phù hợp với nội dung HTML hoặc thuộc tính. Dữ liệu dạng văn bản không cần chèn dưới dạng HTML."),
            ("Kiểm tra bằng văn bản vô hại", "Dùng chuỗi chứa ký tự đặc biệt để xác nhận trang hiển thị chúng như văn bản và giữ nguyên chức năng tìm kiếm hoặc biểu mẫu."),
        )),
        "stored": ("XSS lưu trữ", (
            ("Tìm và cách ly nội dung đã lưu", "Rà soát bình luận, đánh giá hoặc nội dung có thể xuất hiện với nhiều người. Giữ bản sao phục vụ điều tra trước khi ẩn mục đáng ngờ."),
            ("Sửa mọi nơi hiển thị dữ liệu", "Mã hóa đầu ra theo ngữ cảnh. Nếu cho phép nội dung định dạng, dùng thư viện làm sạch HTML theo danh sách cho phép."),
            ("Xác minh các bản ghi cũ", "Rà soát dữ liệu có trước bản vá và kiểm thử trang công khai, trang quản trị, bản xem trước. Đối chiếu người dùng đã xem nếu có bằng chứng thực tế."),
        )),
        "dom": ("XSS phía trình duyệt (DOM)", (
            ("Rà soát JavaScript trên trang", "Xác định nơi dữ liệu từ URL, tin nhắn hoặc bộ nhớ trình duyệt được đưa vào DOM."),
            ("Ưu tiên API thao tác văn bản", "Dùng textContent cho văn bản và tạo phần tử bằng API DOM phù hợp. Rà soát các chỗ gán HTML trực tiếp."),
            ("Kiểm thử luồng trên trình duyệt", "Mở trang với đầu vào mẫu vô hại và kiểm tra dữ liệu xuất hiện như văn bản ở mọi trạng thái giao diện."),
        )),
    },
    "CmdI": {
        "diagnostics": ("Đầu vào không tin cậy trong chức năng chẩn đoán", (
            ("Xác định chức năng chẩn đoán liên quan", "Đối chiếu log ứng dụng với log tiến trình, kiểm tra thao tác nào đã được yêu cầu và quyền của tài khoản dịch vụ."),
            ("Dùng tác vụ và tham số cố định", "Thay lời gọi shell bằng thư viện hoặc API chẩn đoán. Chỉ cho phép các tác vụ và giá trị đã được định nghĩa trước."),
            ("Kiểm thử quyền và đầu vào", "Xác nhận tài khoản thường chỉ có quyền phù hợp và đầu vào ngoài danh sách bị từ chối trước khi xử lý."),
        )),
        "file-processing": ("Tham số ngoài dự kiến khi xử lý tệp", (
            ("Rà soát nơi nhận tên và loại tệp", "Xác định cách dịch vụ đặt tên tệp và tham số nào được chuyển cho trình xử lý."),
            ("Dùng tên nội bộ và cô lập trình xử lý", "Đặt tên tệp phía máy chủ, dùng thư viện xử lý tệp hoặc truyền tham số tách biệt cho công cụ cố định. Cấp quyền ghi trong vùng tạm cần thiết."),
            ("Kiểm thử xử lý tệp hợp lệ", "Dùng tệp vô hại có tên chứa khoảng trắng và ký tự đặc biệt để xác nhận trình xử lý chỉ thao tác trên tệp đã chọn."),
        )),
        "process": ("Tiến trình hệ thống ngoài dự kiến", (
            ("Kiểm tra cây tiến trình", "Đối chiếu tiến trình cha, tài khoản chạy, thời điểm và log máy chủ. Ghi nhận dấu vết trước khi can thiệp."),
            ("Khoanh vùng nếu có bằng chứng", "Nếu xác nhận tiến trình trái phép, cô lập dịch vụ bị ảnh hưởng và rà soát tệp thay đổi hoặc kết nối của tiến trình đó."),
            ("Khắc phục điểm gọi và theo dõi", "Loại bỏ lời gọi shell ngoài nhu cầu, giảm quyền tài khoản dịch vụ và cảnh báo khi xuất hiện tiến trình con bất thường."),
        )),
    },
    "PathTraversal": {
        "document": ("Truy cập tài liệu ngoài thư mục cho phép", (
            ("Đối chiếu tệp thực đã được truy cập", "Kiểm tra log của chức năng tải tài liệu và xác minh thao tác đọc có thành công hay không."),
            ("Tra tài liệu bằng mã và kiểm tra quyền", "Ánh xạ mã tài liệu tới tệp phía máy chủ. Kiểm tra quyền trên từng tài liệu và xác nhận đường dẫn đã phân giải nằm trong thư mục được phép."),
            ("Kiểm thử với tài liệu giả ngoài phạm vi", "Xác nhận yêu cầu không được cấp quyền bị từ chối và tài liệu hợp lệ vẫn tải được."),
        )),
        "archive": ("Đường dẫn bất thường khi giải nén", (
            ("Rà soát danh sách mục và tệp đầu ra", "Kiểm tra thư mục đích cùng các thay đổi tệp quanh thời điểm giải nén. Tạm giữ gói có dấu hiệu bất thường để xem xét."),
            ("Kiểm tra từng mục trước khi ghi", "Dùng thư viện giải nén hỗ trợ kiểm tra an toàn, giải nén trong vùng tạm riêng và từ chối mục có đích nằm ngoài vùng đó hoặc là liên kết."),
            ("Kiểm thử với gói giả lập", "Xác nhận gói hợp lệ vẫn xử lý được và gói có đường dẫn ngoài thư mục đích bị từ chối."),
        )),
        "symlink": ("Truy cập ngoài thư mục qua liên kết tệp", (
            ("Kiểm tra liên kết và đích thực", "Rà soát liên kết trong cây thư mục và đối chiếu quyền sửa liên kết với tài khoản dịch vụ."),
            ("Giới hạn việc theo liên kết khi mở tệp", "Chặn theo liên kết nếu chức năng không cần. Với chức năng cần liên kết, kiểm tra ràng buộc thư mục tại thời điểm mở tệp."),
            ("Kiểm thử quyền và đích liên kết", "Dùng tệp mẫu để kiểm tra cả liên kết được phép và liên kết trỏ ra ngoài phạm vi của dịch vụ."),
        )),
    },
}

VARIANTS = {
    group: {key: label for key, (label, _) in options.items()}
    for group, options in PROFILES.items()
}


def guidance_for(event):
    options = PROFILES.get(event.get("attack_type"), {})
    return next(
        (steps for label, steps in options.values() if label == event.get("demo_variant")),
        (),
    )
