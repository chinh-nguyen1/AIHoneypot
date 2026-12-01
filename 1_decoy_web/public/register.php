<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $fullname = $_POST['fullname'] ?? '';
    $email = $_POST['email'] ?? '';
    $password = $_POST['password'] ?? '';

    $message = "<div class='mb-4 p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm flex items-center gap-2'><i class='fa-solid fa-circle-check'></i><span>Đăng ký tài khoản thành công! <a href='login.php' class='font-bold underline hover:text-emerald-800'>Đăng nhập ngay</a></span></div>";
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - Đăng ký tài khoản</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
</head>
<body class="bg-sky-50 text-slate-800 antialiased flex flex-col min-h-screen">

    <!-- Header -->
    <header class="bg-gradient-to-r from-sky-700 via-sky-600 to-sky-700 text-white shadow-md">
        <div class="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
            <a href="index.php" class="flex items-center gap-2.5">
                <div class="bg-white/15 p-1.5 rounded-xl border border-white/25">
                    <svg class="w-8 h-8 text-white" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect x="3" y="3" width="34" height="34" rx="9" stroke="currentColor" stroke-width="2.8"/>
                        <path d="M12 14H28M20 14V28" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                        <circle cx="28" cy="26" r="3" fill="#38bdf8"/>
                    </svg>
                </div>
                <span class="font-extrabold text-xl tracking-tight">TECHSTORE.VN</span>
            </a>
            <div class="flex items-center gap-2 text-sm">
                <a href="index.php" class="bg-white/15 hover:bg-white/25 px-4 py-2 rounded-full font-medium transition">Trang chủ</a>
                <a href="login.php" class="bg-white text-sky-600 hover:bg-sky-50 px-4 py-2 rounded-full font-semibold shadow-sm transition">Đăng nhập</a>
            </div>
        </div>
    </header>

    <main class="flex-1 flex items-center justify-center px-4 py-10">
        <div class="w-full max-w-md bg-white rounded-3xl border border-sky-100 shadow-xl p-7 sm:p-8">
            <div class="text-center mb-6">
                <div class="w-14 h-14 bg-sky-50 text-sky-600 rounded-2xl flex items-center justify-center mx-auto mb-3 text-2xl">
                    <i class="fa-solid fa-user-plus"></i>
                </div>
                <h1 class="text-2xl font-extrabold text-slate-900">Tạo tài khoản TechStore</h1>
                <p class="text-sm text-slate-500 mt-1">Tích điểm đổi quà & nhận voucher giảm giá đến 500.000đ</p>
            </div>

            <?= $message ?>

            <form method="POST" class="space-y-4">
                <div>
                    <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1.5">Họ và tên</label>
                    <div class="relative">
                        <span class="absolute left-3.5 top-3 text-slate-400"><i class="fa-regular fa-id-card"></i></span>
                        <input type="text" name="fullname" placeholder="Nguyễn Văn A" class="w-full pl-10 pr-4 py-2.5 border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100" required>
                    </div>
                </div>
                <div>
                    <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1.5">Địa chỉ Email</label>
                    <div class="relative">
                        <span class="absolute left-3.5 top-3 text-slate-400"><i class="fa-regular fa-envelope"></i></span>
                        <input type="email" name="email" placeholder="email@domain.com" class="w-full pl-10 pr-4 py-2.5 border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100" required>
                    </div>
                </div>
                <div>
                    <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1.5">Mật khẩu</label>
                    <div class="relative">
                        <span class="absolute left-3.5 top-3 text-slate-400"><i class="fa-solid fa-lock"></i></span>
                        <input type="password" name="password" placeholder="Tối thiểu 6 ký tự" class="w-full pl-10 pr-4 py-2.5 border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100" required>
                    </div>
                </div>
                <button type="submit" class="w-full bg-sky-600 hover:bg-sky-500 text-white font-bold py-3 rounded-xl text-sm shadow-md transition">
                    Đăng ký tài khoản
                </button>
            </form>

            <div class="mt-6 pt-5 border-t border-slate-100 text-center text-sm text-slate-600">
                Đã có tài khoản?
                <a href="login.php" class="text-sky-600 hover:text-sky-500 font-bold hover:underline ml-1">Đăng nhập ngay</a>
            </div>
        </div>
    </main>

    <footer class="bg-sky-700 text-sky-100">
        <div class="max-w-7xl mx-auto px-4 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs">
            <div><strong class="text-white">TECHSTORE.VN</strong> • Hotline hỗ trợ: <strong class="text-white">1900.8866</strong></div>
            <div>© 2026 TechStore Việt Nam.</div>
        </div>
    </footer>
</body>
</html>
