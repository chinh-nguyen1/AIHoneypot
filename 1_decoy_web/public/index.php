<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();
require_once __DIR__ . '/../config/db.php';
$products = require __DIR__ . '/../config/store_catalog.php';
require_once __DIR__ . '/../config/store_product_image.php';
$picks = [$products[2], $products[3]];
$featured = $products[5];
$categories = [];
foreach ($products as $product) {
    $categories[$product['tone']] = $product['category'];
}
$category = $_GET['category'] ?? '';
if (!is_string($category) || !isset($categories[$category])) {
    $category = '';
}
if ($category !== '') {
    $products = array_filter($products, static fn ($product) => $product['tone'] === $category);
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>TechStore – Sản phẩm công nghệ</title>
    <link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <div class="store-home-hero">
            <section class="store-hero">
                <div>
                    <h1>Nâng tầm trải nghiệm công nghệ</h1>
                    <p>Khám phá điện thoại, máy tính, tai nghe và đồng hồ tại TechStore.</p>
                    <a href="#catalog-title" class="store-button">Khám phá sản phẩm</a>
                </div>
                <a href="product_detail.php?id=5" class="store-featured">
                    <?php store_product_image($featured, false); ?>
                    <strong><?= $featured['name'] ?></strong>
                </a>
            </section>
            <aside class="store-home-picks" aria-label="Sản phẩm đáng chú ý">
                <a href="product_detail.php?id=2" class="store-pick"><?php store_product_image($picks[0], false); ?><strong>MacBook Pro M3</strong></a>
                <a href="product_detail.php?id=3" class="store-pick"><?php store_product_image($picks[1], false); ?><strong>Sony WH-1000XM5</strong></a>
            </aside>
        </div>
        <section class="store-catalog" aria-labelledby="catalog-title">
            <div class="store-section-title"><h2 id="catalog-title">Sản phẩm nổi bật</h2><span><?= count($products) ?> sản phẩm</span></div>
            <nav class="store-filters" aria-label="Danh mục sản phẩm">
                <a href="index.php"<?= $category === '' ? ' aria-current="page"' : '' ?>>Tất cả</a>
                <?php foreach ($categories as $slug => $label): ?>
                    <a href="index.php?category=<?= rawurlencode($slug) ?>"<?= $category === $slug ? ' aria-current="page"' : '' ?>><?= $label ?></a>
                <?php endforeach; ?>
            </nav>
            <div class="store-grid">
                <?php foreach ($products as $id => $product): ?>
                    <?php require __DIR__ . '/../config/store_product_card.php'; ?>
                <?php endforeach; ?>
            </div>
        </section>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
