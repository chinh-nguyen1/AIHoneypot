<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$order_code = $_GET['order_code'] ?? '';
$search_result = '';

if ($order_code) {
    // CỐ Ý BỎ LỌC CÂU LỆNH SQL ĐỂ TẠO MỒI NHỬ SQL INJECTION TRA CỨU ĐƠN HÀNG
    $sql = "SELECT * FROM raw_logs WHERE client_ip = '$order_code'";
    $conn->query($sql);
    
    $search_result = 'Mã đơn hàng ' . $order_code . ' không tồn tại trên hệ thống.';
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>TechStore - Giỏ Hàng & Tra Cứu Đơn Hàng</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <h1 class="store-page-title">Giỏ hàng của bạn</h1>
        <div class="store-columns">
            <section class="store-panel store-basket" aria-label="Sản phẩm trong giỏ">
                <ul data-basket-items><li>Giỏ hàng đang trống.</li></ul>
                <strong class="store-subtotal">Tạm tính <span data-basket-total>0 ₫</span></strong>
                <a href="index.php" data-continue-shopping>Tiếp tục mua sắm</a>
                <span data-basket-status role="status"></span>
            </section>
            <section class="store-panel">
                <h2>Tra cứu đơn hàng</h2>
                <form method="GET" class="store-fields">
                    <label for="order-code">Mã đơn hàng</label>
                    <input id="order-code" type="text" name="order_code" value="<?= htmlspecialchars(is_string($order_code) ? $order_code : '', ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?>" placeholder="Ví dụ ORD12345">
                    <button type="submit">Tra cứu</button>
                </form>
                <?php if ($search_result !== ''): ?>
                    <p class="store-notice store-notice--error" role="status"><?= htmlspecialchars($search_result, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></p>
                <?php endif; ?>
            </section>
        </div>
        <script type="application/json" data-catalog><?= json_encode(require __DIR__ . '/../config/store_catalog.php', JSON_HEX_TAG | JSON_THROW_ON_ERROR) ?></script>
        <script src="basket.js" defer></script>
        
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
