<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

$query = $_GET['q'] ?? '';

$all_products = [
    ['id' => 1, 'name' => 'iPhone 16 Pro Max 256GB Chính hãng', 'price' => '32.990.000đ', 'old_price' => '34.990.000đ', 'specs' => 'Chip A18 Pro • 6.9" OLED', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=iPhone+16+Pro+Max'],
    ['id' => 2, 'name' => 'MacBook Pro 14 M4 16GB/512GB', 'price' => '39.990.000đ', 'old_price' => '43.990.000đ', 'specs' => 'Apple M4 • Liquid Retina XDR', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=MacBook+Pro+M4'],
    ['id' => 3, 'name' => 'Tai nghe chống ồn Sony WH-1000XM5', 'price' => '6.990.000đ', 'old_price' => '8.490.000đ', 'specs' => 'ANC thông minh • Pin 30h', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Sony+WH-1000XM5'],
    ['id' => 4, 'name' => 'Apple Watch Series 10 GPS 42mm', 'price' => '10.290.000đ', 'old_price' => '11.490.000đ', 'specs' => 'Chip S10 • Đo ECG', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Apple+Watch+S10'],
    ['id' => 5, 'name' => 'Samsung Galaxy S25 Ultra 512GB', 'price' => '29.490.000đ', 'old_price' => '33.990.000đ', 'specs' => 'Snapdragon 8 Elite • 200MP', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Galaxy+S25+Ultra'],
    ['id' => 6, 'name' => 'ASUS ROG Zephyrus G16 OLED RTX 4070', 'price' => '48.990.000đ', 'old_price' => '54.990.000đ', 'specs' => 'Core Ultra 9 • 32GB RAM', 'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=ASUS+ROG+G16']
];

$matched = [];
if ($query !== '') {
    foreach ($all_products as $item) {
        if (stripos($item['name'], $query) !== false || stripos($item['specs'], $query) !== false) {
            $matched[] = $item;
        }
    }
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - Tìm kiếm sản phẩm</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
</head>
<body class="bg-sky-50 text-slate-800 antialiased flex flex-col min-h-screen">

    <!-- Header -->
    <header class="bg-gradient-to-r from-sky-700 via-sky-600 to-sky-700 text-white sticky top-0 z-50 shadow-md">
        <div class="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
            <a href="index.php" class="flex items-center gap-2.5 shrink-0">
                <div class="bg-white/15 p-1.5 rounded-xl border border-white/25">
                    <svg class="w-8 h-8 text-white" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect x="3" y="3" width="34" height="34" rx="9" stroke="currentColor" stroke-width="2.8"/>
                        <path d="M12 14H28M20 14V28" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                        <circle cx="28" cy="26" r="3" fill="#38bdf8"/>
                    </svg>
                </div>
                <span class="font-extrabold text-xl tracking-tight">TECHSTORE.VN</span>
            </a>

            <div class="flex items-center gap-2">
                <a href="index.php" class="bg-white/15 hover:bg-white/25 text-white px-3.5 py-2 rounded-full text-sm font-medium transition">Trang chủ</a>
                <a href="login.php" class="bg-white text-sky-600 hover:bg-sky-50 px-3.5 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-regular fa-user"></i><span class="hidden sm:inline">Đăng nhập</span>
                </a>
                <a href="cart.php" class="bg-white text-sky-600 hover:bg-sky-50 px-4 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-solid fa-cart-shopping"></i><span class="hidden sm:inline">Giỏ hàng</span>
                </a>
            </div>
        </div>
    </header>

    <main class="flex-1 max-w-7xl w-full mx-auto px-4 py-8">
        <!-- Search Box -->
        <div class="bg-white rounded-3xl border border-sky-100 shadow-sm p-6 sm:p-8 mb-8">
            <h1 class="text-xl sm:text-2xl font-extrabold text-slate-900 mb-4 flex items-center gap-2">
                <i class="fa-solid fa-magnifying-glass text-sky-600"></i> Tìm kiếm sản phẩm TechStore
            </h1>
            <form method="GET" class="flex flex-col sm:flex-row gap-3">
                <div class="relative flex-1">
                    <input type="text" name="q" value="<?= $query ?>" placeholder="Nhập tên điện thoại, laptop, tai nghe cần tìm..." class="w-full pl-4 pr-4 py-3 border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100">
                </div>
                <button type="submit" class="bg-sky-600 hover:bg-sky-500 text-white font-bold px-6 py-3 rounded-xl text-sm shadow-sm transition flex items-center justify-center gap-2">
                    <i class="fa-solid fa-magnifying-glass"></i> Tìm kiếm
                </button>
            </form>

            <div class="flex flex-wrap items-center gap-2 mt-4 text-xs">
                <span class="text-slate-500 font-medium">Từ khóa gợi ý:</span>
                <a href="search.php?q=iPhone" class="px-3 py-1 bg-sky-50 text-sky-600 hover:bg-sky-100 rounded-full font-medium transition">iPhone</a>
                <a href="search.php?q=MacBook" class="px-3 py-1 bg-sky-50 text-sky-600 hover:bg-sky-100 rounded-full font-medium transition">MacBook</a>
                <a href="search.php?q=Samsung" class="px-3 py-1 bg-sky-50 text-sky-600 hover:bg-sky-100 rounded-full font-medium transition">Samsung</a>
                <a href="search.php?q=Sony" class="px-3 py-1 bg-sky-50 text-sky-600 hover:bg-sky-100 rounded-full font-medium transition">Sony</a>
            </div>

            <?php if ($query): ?>
                <!-- CỐ Ý IN TRỰC TIẾP KHÔNG ESCAPE ĐỂ TẠO BẪY REFLECTED XSS -->
                <div class="mt-5 p-4 rounded-xl bg-sky-50 border border-sky-200 text-sm text-slate-700">
                    Kết quả cho: <b class="text-sky-700"><?= $query ?></b>
                </div>
            <?php endif; ?>
        </div>

        <!-- Results Grid -->
        <?php if ($query): ?>
            <?php if (!empty($matched)): ?>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                    <?php foreach ($matched as $p): ?>
                        <div class="bg-white rounded-2xl border border-sky-100 p-4 shadow-sm hover:shadow-lg transition flex flex-col justify-between">
                            <div>
                                <a href="product_detail.php?id=<?= $p['id'] ?>" class="block aspect-square bg-slate-50 rounded-xl overflow-hidden mb-3">
                                    <img src="<?= $p['img'] ?>" alt="<?= $p['name'] ?>" class="w-full h-full object-cover">
                                </a>
                                <a href="product_detail.php?id=<?= $p['id'] ?>" class="font-bold text-slate-800 hover:text-sky-600 text-sm line-clamp-2"><?= $p['name'] ?></a>
                                <p class="text-xs text-slate-500 mt-1"><?= $p['specs'] ?></p>
                            </div>
                            <div class="mt-4 pt-3 border-t border-slate-100">
                                <div class="flex items-baseline gap-2 mb-3">
                                    <span class="text-base font-extrabold text-red-600"><?= $p['price'] ?></span>
                                    <span class="text-xs text-slate-400 line-through"><?= $p['old_price'] ?></span>
                                </div>
                                <a href="product_detail.php?id=<?= $p['id'] ?>" class="block text-center bg-sky-600 hover:bg-sky-500 text-white font-semibold py-2 rounded-xl text-sm transition">Xem chi tiết</a>
                            </div>
                        </div>
                    <?php endforeach; ?>
                </div>
            <?php else: ?>
                <div class="bg-white rounded-2xl border border-sky-100 p-8 text-center">
                    <i class="fa-solid fa-box-open text-4xl text-sky-300 mb-3"></i>
                    <p class="text-slate-600 font-medium">Không tìm thấy sản phẩm phù hợp với từ khóa của bạn.</p>
                    <a href="index.php" class="inline-block mt-4 bg-sky-600 hover:bg-sky-500 text-white font-semibold px-5 py-2.5 rounded-xl text-sm transition">Xem sản phẩm nổi bật</a>
                </div>
            <?php endif; ?>
        <?php endif; ?>
    </main>

    <footer class="bg-sky-700 text-sky-100 mt-auto">
        <div class="max-w-7xl mx-auto px-4 py-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
            <div><strong class="text-white">TECHSTORE.VN</strong> • 128 Thái Hà, Đống Đa, Hà Nội • Hotline: <strong class="text-white">1900.8866</strong></div>
            <div>© 2026 TechStore Việt Nam.</div>
        </div>
    </footer>
</body>
</html>
