<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

$query = is_string($_GET['q'] ?? null) ? trim($_GET['q']) : '';
$catalog = require __DIR__ . '/../config/store_catalog.php';
$products = array_filter($catalog, static function ($product) use ($query) {
    return $query === '' || stripos(implode(' ', [$product['name'], $product['category'], $product['brand']]), $query) !== false;
});
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>TechStore – Tìm kiếm</title>
    <link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <section class="store-panel store-search-panel">
            <h1>Tìm sản phẩm</h1>
            <form method="GET" class="store-search">
                <input type="search" name="q" value="<?= htmlspecialchars($query, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?>" aria-label="Tên sản phẩm" placeholder="Tên sản phẩm, danh mục hoặc thương hiệu">
                <button type="submit">Tìm kiếm</button>
            </form>
            <nav class="store-filters" aria-label="Từ khóa phổ biến">
                <?php foreach (['iPhone', 'MacBook', 'Samsung', 'Sony'] as $keyword): ?>
                    <a href="search.php?q=<?= rawurlencode($keyword) ?>"<?= $query === $keyword ? ' aria-current="page"' : '' ?>><?= $keyword ?></a>
                <?php endforeach; ?>
            </nav>
        </section>
        <div class="store-section-title"><h2>Kết quả tìm kiếm</h2><span><?= count($products) ?> sản phẩm</span></div>
        <?php if (!$products): ?>
            <p class="store-panel">Không tìm thấy sản phẩm phù hợp. Thử một từ khóa khác.</p>
        <?php endif; ?>
        <div class="store-grid">
            <?php foreach ($products as $id => $product): ?>
                <?php require __DIR__ . '/../config/store_product_card.php'; ?>
            <?php endforeach; ?>
        </div>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
