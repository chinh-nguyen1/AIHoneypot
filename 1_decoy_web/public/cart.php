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
    
    $search_result = "<div class='mt-4 p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-600 text-sm flex items-center gap-2'><i class='fa-solid fa-circle-exclamation'></i><span>Mã đơn hàng '<b>$order_code</b>' không tồn tại trên hệ thống!</span></div>";
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - Giỏ hàng & Tra cứu đơn hàng</title>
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
                <a href="index.php" class="bg-white/15 hover:bg-white/25 text-white px-3.5 py-2 rounded-full text-sm font-medium transition">Trang chủ</a>
                <a href="login.php" class="bg-white text-sky-600 hover:bg-sky-50 px-3.5 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-regular fa-user"></i><span class="hidden sm:inline">Đăng nhập</span>
                </a>
            </div>
        </div>
    </header>

    <main class="flex-1 max-w-6xl w-full mx-auto px-4 py-8">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <!-- Cart Section -->
            <div class="lg:col-span-7 bg-white rounded-3xl border border-sky-100 shadow-sm p-6 sm:p-8 flex flex-col justify-between">
                <div>
                    <h1 class="text-xl sm:text-2xl font-extrabold text-slate-900 flex items-center gap-2.5 mb-6">
                        <span class="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center"><i class="fa-solid fa-cart-shopping"></i></span>
                        Giỏ hàng của bạn
                    </h1>
                    <div class="border-2 border-dashed border-sky-100 rounded-2xl py-12 px-4 text-center bg-sky-50/40">
                        <i class="fa-solid fa-bag-shopping text-5xl text-sky-300 mb-3"></i>
                        <p class="text-slate-700 font-semibold">Hiện chưa có sản phẩm nào trong giỏ hàng.</p>
                        <p class="text-xs text-slate-500 mt-1 mb-5">Khám phá hàng trăm thiết bị công nghệ chính hãng đang giảm giá đến 30%!</p>
                        <a href="index.php" class="inline-flex items-center gap-2 bg-sky-600 hover:bg-sky-500 text-white font-bold px-6 py-3 rounded-xl text-sm shadow-sm transition">
                            <i class="fa-solid fa-arrow-left"></i> Tiếp tục mua sắm
                        </a>
                    </div>
                </div>
                <div class="mt-6 pt-4 border-t border-slate-100 grid grid-cols-2 gap-3 text-xs text-slate-500">
                    <div class="flex items-center gap-2"><i class="fa-solid fa-shield-halved text-sky-600"></i> Đổi trả miễn phí 30 ngày</div>
                    <div class="flex items-center gap-2"><i class="fa-solid fa-truck-fast text-sky-600"></i> Giao nhanh toàn quốc</div>
                </div>
            </div>

            <!-- Order Lookup Section -->
            <div class="lg:col-span-5 bg-white rounded-3xl border border-sky-100 shadow-sm p-6 sm:p-8">
                <h2 class="text-xl font-extrabold text-slate-900 flex items-center gap-2.5 mb-2">
                    <span class="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center"><i class="fa-solid fa-box-open"></i></span>
                    Tra cứu trạng thái đơn hàng
                </h2>
                <p class="text-sm text-slate-500 mb-5">Nhập mã đơn hàng TechStore để kiểm tra hành trình vận chuyển và hóa đơn điện tử.</p>

                <form method="GET" class="space-y-3">
                    <div>
                        <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1.5">Mã đơn hàng</label>
                        <input type="text" name="order_code" value="<?= $order_code ?>" placeholder="Nhập mã đơn hàng (VD: ORD12345)" class="w-full px-4 py-3 border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100">
                    </div>
                    <button type="submit" class="w-full bg-sky-600 hover:bg-sky-500 text-white font-bold py-3 rounded-xl text-sm shadow-sm transition flex items-center justify-center gap-2">
                        <i class="fa-solid fa-magnifying-glass"></i> Tra cứu ngay
                    </button>
                </form>

                <?= $search_result ?>

                <div class="mt-6 bg-sky-50 rounded-2xl p-4 border border-sky-100 text-xs text-slate-600 space-y-1.5">
                    <div class="font-bold text-sky-700"><i class="fa-solid fa-headset mr-1.5"></i>Hỗ trợ đơn hàng 24/7</div>
                    <p>Tổng đài CSKH: <strong class="text-slate-800">1900.8866</strong> (nhánh 2)</p>
                    <p>Email: <strong class="text-slate-800">donhang@techstore.vn</strong></p>
                </div>
            </div>
        </div>
    </main>

    <footer class="bg-sky-700 text-sky-100 mt-auto">
        <div class="max-w-7xl mx-auto px-4 py-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
            <div><strong class="text-white">TECHSTORE.VN</strong> • 128 Thái Hà, Đống Đa, Hà Nội • Hotline: <strong class="text-white">1900.8866</strong></div>
            <div>© 2026 TechStore Việt Nam.</div>
        </div>
    </footer>
</body>
</html>
