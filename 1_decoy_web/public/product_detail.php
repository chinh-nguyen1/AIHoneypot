<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$product_id = $_GET['id'] ?? '1';

// CỐ Ý BỎ LỌC ĐỂ TẠO MỒI NHỬ SQL INJECTION QUA THAM SỐ GET ?id=
$sql = "SELECT * FROM raw_logs WHERE id = $product_id"; 
$conn->query($sql); // Chạy query mồi

$catalog = [
    '1' => [
        'sku' => 'TS-IP16PM-256',
        'name' => 'iPhone 16 Pro Max 256GB - Chính hãng VN/A',
        'brand' => 'Apple',
        'price' => '32.990.000đ',
        'installment' => '2.749.000đ/tháng',
        'rating' => '4.9',
        'reviews' => 128,
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=iPhone+16+Pro+Max',
        'desc' => 'Chip A18 Pro tiến trình 3nm thế hệ mới, khung Titan cấp 5 siêu bền, nút Camera Control cảm ứng lực và hệ thống 3 camera 48MP quay video 4K 120fps Dolby Vision.',
        'specs' => [
            'Màn hình' => '6.9 inch Super Retina XDR OLED, ProMotion 120Hz',
            'Vi xử lý' => 'Apple A18 Pro 6 nhân',
            'RAM / Bộ nhớ' => '8GB / 256GB NVMe',
            'Camera sau' => '48MP + 48MP + 12MP Tele 5x',
            'Pin & Sạc' => '4685 mAh, sạc nhanh USB-C & MagSafe 25W',
            'Bảo hành' => '12 tháng chính hãng Apple Việt Nam'
        ],
        'variants' => [
            ['label' => '256GB', 'price' => '32.990.000đ', 'active' => true],
            ['label' => '512GB', 'price' => '38.990.000đ', 'active' => false],
            ['label' => '1TB', 'price' => '44.990.000đ', 'active' => false]
        ],
        'colors' => ['Titan Tự Nhiên', 'Titan Đen', 'Titan Sa Mạc', 'Titan Trắng']
    ],
    '2' => [
        'sku' => 'TS-MBP14-M4',
        'name' => 'MacBook Pro 14 M4 16GB/512GB - Chính hãng Apple VN',
        'brand' => 'Apple',
        'price' => '39.990.000đ',
        'installment' => '3.332.000đ/tháng',
        'rating' => '4.9',
        'reviews' => 84,
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=MacBook+Pro+M4',
        'desc' => 'Hiệu năng đột phá với chip Apple M4 10 nhân CPU & 10 nhân GPU, màn hình Liquid Retina XDR độ sáng 1600 nits và thời lượng pin lên đến 24 giờ.',
        'specs' => [
            'Màn hình' => '14.2 inch Liquid Retina XDR, 120Hz ProMotion',
            'Vi xử lý' => 'Apple M4 (10-Core CPU / 10-Core GPU)',
            'RAM / Ổ cứng' => '16GB Unified / 512GB SSD',
            'Cổng kết nối' => '3x Thunderbolt 4, HDMI, SDXC, MagSafe 3',
            'Trọng lượng' => '1.55 kg',
            'Bảo hành' => '12 tháng chính hãng'
        ],
        'variants' => [
            ['label' => '16GB / 512GB', 'price' => '39.990.000đ', 'active' => true],
            ['label' => '16GB / 1TB', 'price' => '44.990.000đ', 'active' => false],
            ['label' => '24GB / 1TB', 'price' => '49.990.000đ', 'active' => false]
        ],
        'colors' => ['Đen Không Gian', 'Bạc']
    ],
    '3' => [
        'sku' => 'TS-SONY-XM5',
        'name' => 'Tai nghe chụp tai Sony WH-1000XM5 - Chính hãng',
        'brand' => 'Sony',
        'price' => '6.990.000đ',
        'installment' => '582.000đ/tháng',
        'rating' => '4.8',
        'reviews' => 95,
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Sony+WH-1000XM5',
        'desc' => 'Trang bị 8 micro cùng 2 bộ xử lý chống ồn HD QN1 và V1 mang lại không gian âm nhạc tĩnh lặng tuyệt đối cùng chuẩn âm thanh Hi-Res Audio.',
        'specs' => [
            'Driver' => '30mm sợi carbon tổng hợp',
            'Chống ồn' => 'Chống ồn chủ động ANC thông minh AI',
            'Kết nối' => 'Bluetooth 5.2, Multipoint 2 thiết bị',
            'Thời lượng pin' => '30 giờ (bật ANC), sạc 3 phút nghe 3 giờ',
            'Trọng lượng' => '250g',
            'Bảo hành' => '12 tháng chính hãng Sony'
        ],
        'variants' => [
            ['label' => 'Bản Tiêu Chuẩn', 'price' => '6.990.000đ', 'active' => true]
        ],
        'colors' => ['Đen Nhám', 'Bạc Bạch Kim', 'Xanh Midnight']
    ],
    '4' => [
        'sku' => 'TS-AW-S10',
        'name' => 'Apple Watch Series 10 GPS 42mm - Chính hãng VN/A',
        'brand' => 'Apple',
        'price' => '10.290.000đ',
        'installment' => '857.000đ/tháng',
        'rating' => '4.8',
        'reviews' => 62,
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Apple+Watch+S10',
        'desc' => 'Thiết kế mỏng nhẹ nhất từ trước đến nay, màn hình OLED góc nhìn rộng sáng hơn 40%, hỗ trợ theo dõi nhịp tim, ECG và cảnh báo ngưng thở khi ngủ.',
        'specs' => [
            'Màn hình' => 'LTPO3 OLED Always-On 2000 nits',
            'Chip xử lý' => 'Apple S10 SiP lõi kép 64-bit',
            'Chống nước' => '50 mét (WR50), đo độ sâu 6m',
            'Sạc nhanh' => '0% lên 80% trong 30 phút',
            'Bảo hành' => '12 tháng chính hãng'
        ],
        'variants' => [
            ['label' => '42mm GPS', 'price' => '10.290.000đ', 'active' => true],
            ['label' => '46mm GPS', 'price' => '11.190.000đ', 'active' => false]
        ],
        'colors' => ['Đen Bóng Jet Black', 'Vàng Hồng', 'Bạc']
    ],
    '5' => [
        'sku' => 'TS-SS-S25U',
        'name' => 'Samsung Galaxy S25 Ultra 12GB/512GB - Chính hãng',
        'brand' => 'Samsung',
        'price' => '29.490.000đ',
        'installment' => '2.457.000đ/tháng',
        'rating' => '4.9',
        'reviews' => 76,
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Galaxy+S25+Ultra',
        'desc' => 'Sức mạnh Galaxy AI thế hệ mới trên nền vi xử lý Snapdragon 8 Elite for Galaxy, camera chính 200MP zoom quang 5x và bút S-Pen tích hợp.',
        'specs' => [
            'Màn hình' => '6.9 inch Dynamic AMOLED 2X QHD+ 120Hz',
            'Vi xử lý' => 'Snapdragon 8 Elite for Galaxy',
            'RAM / Bộ nhớ' => '12GB / 512GB',
            'Camera sau' => '200MP + 50MP + 50MP + 10MP',
            'Pin & Sạc' => '5000 mAh, sạc nhanh 45W',
            'Bảo hành' => '12 tháng chính hãng Samsung'
        ],
        'variants' => [
            ['label' => '256GB', 'price' => '26.990.000đ', 'active' => false],
            ['label' => '512GB', 'price' => '29.490.000đ', 'active' => true],
            ['label' => '1TB', 'price' => '35.490.000đ', 'active' => false]
        ],
        'colors' => ['Xám Titan', 'Đen Titan', 'Xanh Titan']
    ]
];

$product = $catalog[$product_id] ?? $catalog['1'];
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - <?= htmlspecialchars($product['name']) ?></title>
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

            <form action="search.php" method="GET" class="flex-1 min-w-[220px] max-w-xl order-last md:order-none w-full md:w-auto">
                <div class="relative flex items-center bg-white rounded-full shadow-sm overflow-hidden">
                    <input type="text" name="q" placeholder="Hôm nay bạn muốn tìm kiếm gì?" class="w-full pl-5 pr-12 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:outline-none">
                    <button type="submit" class="absolute right-1.5 bg-sky-50 hover:bg-sky-500 hover:text-white text-sky-600 w-9 h-9 rounded-full flex items-center justify-center transition">
                        <i class="fa-solid fa-magnifying-glass text-sm"></i>
                    </button>
                </div>
            </form>

            <div class="flex items-center gap-2">
                <a href="login.php" class="bg-white text-sky-600 hover:bg-sky-50 px-3.5 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-regular fa-user"></i><span class="hidden sm:inline">Đăng nhập</span>
                </a>
                <a href="cart.php" class="bg-white text-sky-600 hover:bg-sky-50 px-4 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-solid fa-cart-shopping"></i><span class="hidden sm:inline">Giỏ hàng</span>
                </a>
            </div>
        </div>
    </header>

    <!-- Sub-header Bar -->
    <div class="bg-white border-b border-sky-100 text-xs text-slate-600">
        <div class="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
            <div class="flex items-center gap-2 text-slate-500">
                <a href="index.php" class="hover:text-sky-600 font-medium"><i class="fa-solid fa-house mr-1"></i>Trang chủ</a>
                <span>/</span>
                <span class="text-sky-600 font-semibold"><?= htmlspecialchars($product['brand']) ?></span>
                <span>/</span>
                <span class="text-slate-800 font-medium line-clamp-1"><?= htmlspecialchars($product['name']) ?></span>
            </div>
            <div class="hidden md:flex items-center gap-5">
                <a href="cart.php" class="hover:text-sky-600 transition"><i class="fa-solid fa-box text-sky-600 mr-1"></i>Tra cứu đơn hàng</a>
                <span><i class="fa-solid fa-phone text-sky-600 mr-1"></i>Liên hệ: <strong class="text-sky-600">1900.8866</strong></span>
            </div>
        </div>
    </div>

    <main class="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        <div class="bg-white rounded-3xl border border-sky-100 shadow-sm p-5 sm:p-8">
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
                <!-- Left Image Gallery -->
                <div class="lg:col-span-6">
                    <div class="border border-slate-200 rounded-2xl p-6 bg-slate-50/50 flex items-center justify-center relative">
                        <img id="mainProductImg" src="<?= $product['img'] ?>" alt="<?= htmlspecialchars($product['name']) ?>" class="w-full max-w-sm rounded-xl object-contain">
                        <span class="absolute bottom-3 right-3 bg-slate-800/70 text-white text-xs px-2.5 py-1 rounded-full">1 / 4</span>
                    </div>
                    <div class="grid grid-cols-4 gap-3 mt-4">
                        <button type="button" onclick="setMainImg('<?= $product['img'] ?>')" class="border-2 border-sky-600 rounded-xl p-1.5 bg-white">
                            <img src="<?= $product['img'] ?>" alt="Ảnh 1" class="w-full aspect-square object-cover rounded-lg">
                        </button>
                        <button type="button" onclick="setMainImg('https://placehold.co/400x400/f8fafc/0f172a?text=Mat+Lung+Thiet+Ke')" class="border border-slate-200 hover:border-sky-400 rounded-xl p-1.5 bg-white transition">
                            <img src="https://placehold.co/400x400/f8fafc/0f172a?text=Mat+Lung+Thiet+Ke" alt="Ảnh 2" class="w-full aspect-square object-cover rounded-lg">
                        </button>
                        <button type="button" onclick="setMainImg('https://placehold.co/400x400/f8fafc/0f172a?text=Canh+Vien+Chi+Tiet')" class="border border-slate-200 hover:border-sky-400 rounded-xl p-1.5 bg-white transition">
                            <img src="https://placehold.co/400x400/f8fafc/0f172a?text=Canh+Vien+Chi+Tiet" alt="Ảnh 3" class="w-full aspect-square object-cover rounded-lg">
                        </button>
                        <a href="#specsSection" class="border border-slate-200 hover:border-sky-400 rounded-xl p-2 bg-sky-50/50 flex flex-col items-center justify-center text-sky-600 transition">
                            <i class="fa-solid fa-gear text-xl mb-1"></i>
                            <span class="text-[11px] font-semibold text-center">Thông số</span>
                        </a>
                    </div>
                </div>

                <!-- Right Product Options & Buy Box -->
                <div class="lg:col-span-6 space-y-5">
                    <div>
                        <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 leading-snug"><?= htmlspecialchars($product['name']) ?></h1>
                        <div class="flex flex-wrap items-center gap-3 mt-2 text-xs sm:text-sm text-slate-500">
                            <span>SKU: <strong class="text-slate-700"><?= $product['sku'] ?></strong></span>
                            <span>•</span>
                            <span class="flex items-center gap-1 text-amber-500 font-bold">
                                <i class="fa-solid fa-star"></i> <?= $product['rating'] ?>
                            </span>
                            <a href="comment.php?product_id=<?= $product_id ?>" class="text-sky-600 hover:underline font-medium">
                                (<?= $product['reviews'] ?> đánh giá)
                            </a>
                            <span>•</span>
                            <a href="#specsSection" class="text-sky-600 hover:underline flex items-center gap-1">
                                <i class="fa-regular fa-file-lines"></i> Thông số kỹ thuật
                            </a>
                        </div>
                    </div>

                    <!-- Storage / Edition Selector -->
                    <div>
                        <div class="text-sm font-bold text-slate-800 mb-2.5">Phiên bản</div>
                        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                            <?php foreach ($product['variants'] as $v): ?>
                                <button type="button" onclick="selectPrice(this, '<?= $v['price'] ?>')" class="variant-btn relative border-2 <?= $v['active'] ? 'border-sky-600 bg-sky-50' : 'border-slate-200 hover:border-sky-400 bg-white' ?> rounded-xl p-3 text-center transition">
                                    <div class="font-bold text-sm text-slate-900"><?= $v['label'] ?></div>
                                    <div class="text-xs font-bold text-red-600 mt-0.5"><?= $v['price'] ?></div>
                                    <?php if ($v['active']): ?>
                                        <span class="check-badge absolute bottom-0 right-0 bg-sky-600 text-white text-[10px] px-1.5 py-0.5 rounded-tl-lg rounded-br-lg">
                                            <i class="fa-solid fa-check"></i>
                                        </span>
                                    <?php endif; ?>
                                </button>
                            <?php endforeach; ?>
                        </div>
                    </div>

                    <!-- Color Selector -->
                    <div>
                        <div class="text-sm font-bold text-slate-800 mb-2.5">Màu sắc</div>
                        <div class="flex flex-wrap gap-2.5">
                            <?php foreach ($product['colors'] as $idx => $color): ?>
                                <button type="button" onclick="selectColor(this)" class="color-btn relative flex items-center gap-2 border-2 <?= $idx === 0 ? 'border-sky-600 bg-sky-50' : 'border-slate-200 hover:border-sky-400 bg-white' ?> rounded-xl px-4 py-2.5 text-sm font-semibold text-slate-800 transition">
                                    <span class="w-3.5 h-3.5 rounded-full bg-slate-400 border border-slate-300"></span>
                                    <span><?= $color ?></span>
                                </button>
                            <?php endforeach; ?>
                        </div>
                    </div>

                    <!-- Split Price Box (Like Screenshot 3) -->
                    <div class="bg-sky-50 border border-sky-200 rounded-2xl p-4 grid grid-cols-2 divide-x divide-sky-200">
                        <div class="pr-4">
                            <div class="text-xs text-slate-500 font-medium">Giá bán ưu đãi</div>
                            <div id="displayPrice" class="text-2xl sm:text-3xl font-extrabold text-red-600 mt-1"><?= $product['price'] ?></div>
                        </div>
                        <div class="pl-4 flex flex-col justify-center">
                            <div class="text-xs text-slate-500 font-medium">Trả góp 0% chỉ từ</div>
                            <div class="text-base sm:text-lg font-bold text-sky-600 mt-1"><?= $product['installment'] ?></div>
                        </div>
                    </div>

                    <!-- Description -->
                    <p class="text-sm text-slate-600 leading-relaxed bg-slate-50 p-4 rounded-xl border border-slate-100">
                        <?= $product['desc'] ?>
                    </p>

                    <!-- Action Buttons -->
                    <div class="grid grid-cols-1 sm:grid-cols-12 gap-3 pt-1">
                        <button type="button" onclick="alert('Đã thêm <?= addslashes($product['name']) ?> vào giỏ hàng của bạn!')" class="sm:col-span-7 bg-sky-600 hover:bg-sky-500 text-white font-bold py-3.5 px-6 rounded-xl shadow-md transition flex flex-col items-center justify-center">
                            <span class="text-base">MUA NGAY</span>
                            <span class="text-[11px] font-normal text-sky-100">Giao tận nơi hoặc nhận tại cửa hàng</span>
                        </button>
                        <button type="button" onclick="alert('Đã thêm vào giỏ hàng!')" class="sm:col-span-5 border-2 border-sky-600 text-sky-600 hover:bg-sky-50 font-bold py-3.5 px-4 rounded-xl transition flex items-center justify-center gap-2 text-sm">
                            <i class="fa-solid fa-cart-plus text-lg"></i> Thêm vào giỏ
                        </button>
                    </div>

                    <div class="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100 text-sm">
                        <a href="index.php" class="text-slate-600 hover:text-sky-600 font-medium flex items-center gap-1.5">
                            <i class="fa-solid fa-arrow-left"></i> Quay lại trang chủ
                        </a>
                        <a href="comment.php?product_id=<?= $product_id ?>" class="text-sky-600 hover:text-sky-500 font-semibold flex items-center gap-1.5">
                            <i class="fa-regular fa-comments"></i> Xem bình luận & đánh giá
                        </a>
                    </div>
                </div>
            </div>

            <!-- Specs Section -->
            <div id="specsSection" class="mt-10 pt-8 border-t border-slate-100">
                <h2 class="text-xl font-extrabold text-slate-900 mb-4 flex items-center gap-2">
                    <span class="w-1.5 h-6 bg-sky-600 rounded-full"></span> Thông số kỹ thuật chi tiết
                </h2>
                <div class="overflow-hidden rounded-2xl border border-slate-200">
                    <table class="w-full text-sm text-left">
                        <tbody class="divide-y divide-slate-200">
                            <?php $i = 0; foreach ($product['specs'] as $key => $val): $i++; ?>
                                <tr class="<?= $i % 2 === 1 ? 'bg-sky-50/50' : 'bg-white' ?>">
                                    <th class="px-4 py-3 font-semibold text-slate-700 w-1/3"><?= $key ?></th>
                                    <td class="px-4 py-3 text-slate-600"><?= $val ?></td>
                                </tr>
                            <?php endforeach; ?>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="bg-sky-700 text-sky-100 mt-12">
        <div class="max-w-7xl mx-auto px-4 py-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs">
            <div><strong class="text-white text-sm">TECHSTORE.VN</strong> • 128 Thái Hà, Hà Nội • Hotline: <strong class="text-white">1900.8866</strong></div>
            <div>© 2026 TechStore Việt Nam. Bảo hành chính hãng toàn quốc.</div>
        </div>
    </footer>

    <script>
        function setMainImg(url) {
            document.getElementById('mainProductImg').src = url;
        }
        function selectPrice(btn, price) {
            document.getElementById('displayPrice').textContent = price;
            document.querySelectorAll('.variant-btn').forEach(b => {
                b.classList.remove('border-sky-600', 'bg-sky-50');
                b.classList.add('border-slate-200', 'bg-white');
                const badge = b.querySelector('.check-badge');
                if (badge) badge.remove();
            });
            btn.classList.add('border-sky-600', 'bg-sky-50');
            btn.classList.remove('border-slate-200', 'bg-white');
        }
        function selectColor(btn) {
            document.querySelectorAll('.color-btn').forEach(b => {
                b.classList.remove('border-sky-600', 'bg-sky-50');
                b.classList.add('border-slate-200', 'bg-white');
            });
            btn.classList.add('border-sky-600', 'bg-sky-50');
            btn.classList.remove('border-slate-200', 'bg-white');
        }
    </script>
</body>
</html>
