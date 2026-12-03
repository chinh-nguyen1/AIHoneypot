const verifyFirst = [
  ["Đối chiếu nhật ký", "So sánh thời gian, IP nguồn và đường dẫn với log của web server hoặc proxy. Kiểm tra xem có truy cập lặp lại hay lỗi phản hồi bất thường."],
  ["Xác minh tác động", "Kiểm tra trạng thái ứng dụng và dữ liệu liên quan. Nếu thấy thay đổi bất thường, giữ lại bằng chứng và chuyển sự kiện cho người phụ trách."],
  ["Đánh dấu để theo dõi", "Lưu sự kiện và xem lại khi có thêm truy cập từ cùng nguồn hoặc đến cùng đường dẫn."],
];

const byType = new Map([
  ["Normal", [
    ["Đối chiếu với hành vi dự kiến", "Kiểm tra phương thức và đường dẫn có phù hợp với chức năng ứng dụng hay không."],
    ["Theo dõi nếu lặp bất thường", "Nếu cùng nguồn gửi nhiều yêu cầu liên tiếp hoặc làm tăng số lỗi, xem các sự kiện liên quan trước khi quyết định ứng phó."],
  ]],
  ["SQLi", [
    ["Tham số hóa truy vấn", "Rà soát đoạn xử lý đường dẫn này và dùng prepared statements với tham số ràng buộc cho các giá trị nhập vào."],
    ["Giới hạn quyền cơ sở dữ liệu", "Cấp cho tài khoản ứng dụng đúng các quyền cần thiết. Kiểm tra log truy vấn để tìm thao tác đọc hoặc sửa dữ liệu ngoài dự kiến."],
    ["Kiểm thử bản vá", "Dùng kiểm thử hồi quy để xác nhận đầu vào được xử lý như dữ liệu và tính năng hợp lệ vẫn chạy."],
  ]],
  ["XSS", [
    ["Mã hóa đầu ra theo ngữ cảnh", "Rà soát nơi hiển thị dữ liệu đầu vào. Dùng cơ chế mã hóa phù hợp với nội dung HTML, thuộc tính hoặc URL."],
    ["Xử lý nội dung HTML được phép", "Nếu tính năng cần cho phép HTML, dùng bộ lọc HTML theo danh sách cho phép và kiểm tra dữ liệu đã lưu có liên quan."],
    ["Bổ sung chính sách nội dung", "Áp dụng Content Security Policy để giảm khả năng chạy mã ngoài dự kiến. Kiểm thử hiển thị sau khi vá."],
  ]],
  ["CmdI", [
    ["Loại bỏ việc gọi shell", "Ưu tiên thư viện hoặc API chuyên dụng cho thao tác đang thực hiện. Nếu phải gọi công cụ ngoài, dùng danh sách tham số tách biệt và kiểm tra giá trị theo danh sách cho phép."],
    ["Kiểm tra dấu hiệu thực thi", "Đối chiếu log tiến trình, tệp thay đổi và kết nối mạng quanh thời điểm sự kiện. Cô lập dịch vụ nếu có bằng chứng thực thi trái phép."],
    ["Giảm quyền của dịch vụ", "Chạy dịch vụ bằng tài khoản riêng với quyền hệ thống và quyền truy cập tệp tối thiểu."],
  ]],
  ["PathTraversal", [
    ["Ràng buộc đường dẫn vào thư mục cho phép", "Chuẩn hóa đường dẫn rồi kiểm tra đường dẫn thực đã phân giải vẫn nằm trong thư mục được phép."],
    ["Tra cứu tệp bằng mã định danh", "Dùng mã tệp tra từ danh mục phía máy chủ để tránh nhận đường dẫn trực tiếp từ người dùng."],
    ["Kiểm tra tệp có thể đã bị đọc", "Đối chiếu log truy cập tệp và quyền đọc của dịch vụ. Thu hồi thông tin xác thực nếu có bằng chứng lộ lọt."],
  ]],
]);

export function getEventGuidance(event) {
  if (Array.isArray(event.demo_guidance) && event.demo_guidance.length) return event.demo_guidance;
  return event.classification_status === "CLASSIFIED"
    ? byType.get(event.attack_type) ?? verifyFirst
    : verifyFirst;
}
