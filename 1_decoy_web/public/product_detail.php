<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$product_id = $_GET['id'] ?? '1';

// CỐ Ý BỎ LỌC ĐỂ TẠO MỒI NHỬ SQL INJECTION QUA THAM SỐ GET ?id=
$sql = "SELECT * FROM raw_logs WHERE id = $product_id"; 
$conn->query($sql); // Chạy query mồi
$catalog = require __DIR__ . '/../config/store_catalog.php';
require_once __DIR__ . '/../config/store_product_image.php';
$catalogId = is_scalar($product_id) ? filter_var($product_id, FILTER_VALIDATE_INT) : false;
$product = $catalog[$catalogId] ?? null;
if (!$product) http_response_code(404);
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>TechStore – Chi tiết sản phẩm</title>
    <link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
    <script src="basket.js" defer></script>
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <nav class="store-breadcrumb" aria-label="Đường dẫn"><a href="index.php">Trang chủ</a><span aria-hidden="true">/</span><span>Chi tiết sản phẩm</span></nav>
        <?php if ($product): ?>
            <article class="store-panel store-detail">
                <?php store_product_image($product, false); ?>
                <div>
                    <p class="store-category"><?= $product['category'] ?> · <?= $product['brand'] ?></p>
                    <h1><?= $product['name'] ?></h1>
                    <?php if (isset($product['description'])): ?>
                        <p><?= $product['description'] ?></p>
                    <?php endif; ?>
                    <?php if (isset($product['variants'])): ?>
                        <div class="store-options">
                            <label for="store-variant">Dung lượng</label>
                            <select id="store-variant" data-product-variant>
                                <?php foreach ($product['variants'] as $variant => $price): ?>
                                    <option value="<?= $variant ?>" data-price="<?= $price ?>"<?= $variant === $product['default_variant'] ? ' selected' : '' ?>><?= $variant ?></option>
                                <?php endforeach; ?>
                            </select>
                            <label for="store-color">Màu sắc</label>
                            <select id="store-color" data-product-color>
                                <?php foreach ($product['colors'] as $index => $color): ?>
                                    <option value="<?= $index ?>"><?= $color ?></option>
                                <?php endforeach; ?>
                            </select>
                        </div>
                    <?php endif; ?>
                    <p class="store-price" data-product-price aria-live="polite"><?= number_format($product['price'], 0, ',', '.') ?> ₫</p>
                    <button type="button" data-add-product="<?= $catalogId ?>">Thêm vào giỏ hàng</button>
                    <p data-basket-status role="status"></p>
                    <nav class="store-detail-links" aria-label="Liên kết sản phẩm">
                        <a href="cart.php">Xem giỏ hàng</a><a href="comment.php?product_id=<?= $catalogId ?>">Đánh giá sản phẩm</a>
                    </nav>
                </div>
            </article>
        <?php else: ?>
            <section class="store-panel"><h1>Không tìm thấy sản phẩm</h1><p><a href="index.php">Quay lại danh sách sản phẩm</a></p></section>
        <?php endif; ?>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
