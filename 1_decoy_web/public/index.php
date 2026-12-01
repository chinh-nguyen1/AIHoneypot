<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

// Danh sách sản phẩm mẫu TechStore
$flash_sales = [
    [
        'id' => 1,
        'category' => 'phone',
        'name' => 'iPhone 16 Pro Max 256GB VN/A',
        'price' => '32.990.000đ',
        'old_price' => '34.990.000đ',
        'discount' => '-6%',
        'slots' => 'Còn 5/5 suất',
        'specs' => 'Chip A18 Pro • 6.9" Super Retina XDR',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=iPhone+16+Pro+Max'
    ],
    [
        'id' => 2,
        'category' => 'laptop',
        'name' => 'MacBook Pro 14 M4 16GB/512GB',
        'price' => '39.990.000đ',
        'old_price' => '43.990.000đ',
        'discount' => '-9%',
        'slots' => 'Còn 8/10 suất',
        'specs' => 'Apple M4 10-Core • Liquid Retina XDR',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=MacBook+Pro+M4'
    ],
    [
        'id' => 3,
        'category' => 'audio',
        'name' => 'Tai nghe Sony WH-1000XM5',
        'price' => '6.990.000đ',
        'old_price' => '8.490.000đ',
        'discount' => '-18%',
        'slots' => 'Còn 12/15 suất',
        'specs' => 'Chống ồn ANC đỉnh cao • Pin 30 giờ',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Sony+WH-1000XM5'
    ],
    [
        'id' => 4,
        'category' => 'watch',
        'name' => 'Apple Watch Series 10 GPS 42mm',
        'price' => '10.290.000đ',
        'old_price' => '11.490.000đ',
        'discount' => '-10%',
        'slots' => 'Còn 6/10 suất',
        'specs' => 'Màn hình OLED góc rộng • Sạc nhanh 30p',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Apple+Watch+S10'
    ],
    [
        'id' => 5,
        'category' => 'phone',
        'name' => 'Samsung Galaxy S25 Ultra 512GB',
        'price' => '29.490.000đ',
        'old_price' => '33.990.000đ',
        'discount' => '-13%',
        'slots' => 'Còn 4/10 suất',
        'specs' => 'Snapdragon 8 Elite • Camera 200MP AI',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Galaxy+S25+Ultra'
    ]
];

$products = [
    [
        'id' => 1,
        'category' => 'phone',
        'name' => 'iPhone 16 Pro Max 256GB Chính hãng',
        'price' => '32.990.000đ',
        'old_price' => '34.990.000đ',
        'discount' => '-6%',
        'rating' => '4.9',
        'reviews' => 128,
        'specs' => '6.9" • Chip A18 Pro • Titan Tự Nhiên',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=iPhone+16+Pro+Max'
    ],
    [
        'id' => 2,
        'category' => 'laptop',
        'name' => 'MacBook Pro 14 M4 16GB/512GB',
        'price' => '39.990.000đ',
        'old_price' => '43.990.000đ',
        'discount' => '-9%',
        'rating' => '4.9',
        'reviews' => 84,
        'specs' => '14.2" 120Hz • RAM 16GB • SSD 512GB',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=MacBook+Pro+M4'
    ],
    [
        'id' => 3,
        'category' => 'audio',
        'name' => 'Tai nghe chống ồn Sony WH-1000XM5',
        'price' => '6.990.000đ',
        'old_price' => '8.490.000đ',
        'discount' => '-18%',
        'rating' => '4.8',
        'reviews' => 95,
        'specs' => 'Bluetooth 5.2 • Hi-Res Audio • 8 Mic',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Sony+WH-1000XM5'
    ],
    [
        'id' => 4,
        'category' => 'watch',
        'name' => 'Apple Watch Series 10 GPS 42mm',
        'price' => '10.290.000đ',
        'old_price' => '11.490.000đ',
        'discount' => '-10%',
        'rating' => '4.8',
        'reviews' => 62,
        'specs' => 'Chip S10 SiP • Đo ECG • Chống nước 50m',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Apple+Watch+S10'
    ],
    [
        'id' => 5,
        'category' => 'phone',
        'name' => 'Samsung Galaxy S25 Ultra 12GB/512GB',
        'price' => '29.490.000đ',
        'old_price' => '33.990.000đ',
        'discount' => '-13%',
        'rating' => '4.9',
        'reviews' => 76,
        'specs' => '6.9" QHD+ • Bút S-Pen • Pin 5000mAh',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Galaxy+S25+Ultra'
    ],
    [
        'id' => 6,
        'category' => 'laptop',
        'name' => 'ASUS ROG Zephyrus G16 OLED RTX 4070',
        'price' => '48.990.000đ',
        'old_price' => '54.990.000đ',
        'discount' => '-11%',
        'rating' => '4.7',
        'reviews' => 41,
        'specs' => 'Core Ultra 9 • 32GB RAM • 240Hz OLED',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=ASUS+ROG+G16'
    ],
    [
        'id' => 7,
        'category' => 'audio',
        'name' => 'Tai nghe Apple AirPods Pro 2 USB-C',
        'price' => '5.490.000đ',
        'old_price' => '6.190.000đ',
        'discount' => '-11%',
        'rating' => '4.9',
        'reviews' => 214,
        'specs' => 'Chip H2 • Chống ồn chủ động • MagSafe',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=AirPods+Pro+2'
    ],
    [
        'id' => 8,
        'category' => 'accessory',
        'name' => 'Chuột Logitech MX Master 3S Silent',
        'price' => '2.290.000đ',
        'old_price' => '2.790.000đ',
        'discount' => '-18%',
        'rating' => '4.9',
        'reviews' => 153,
        'specs' => '8000 DPI • Cuộn MagSpeed • 3 thiết bị',
        'img' => 'https://placehold.co/400x400/f8fafc/0f172a?text=Logitech+MX+Master+3S'
    ]
];
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - Hệ thống bán lẻ thiết bị công nghệ chính hãng</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        brand: {
                            DEFAULT: '#0284c7',
                            hover: '#0ea5e9',
                            light: '#f0f9ff'
                        }
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-sky-50 text-slate-800 antialiased flex flex-col min-h-screen">

    <!-- Top Header -->
    <header class="bg-gradient-to-r from-sky-700 via-sky-600 to-sky-700 text-white sticky top-0 z-50 shadow-md">
        <div class="max-w-7xl mx-auto px-4 py-3">
            <div class="flex flex-wrap items-center justify-between gap-3">
                <!-- Brand SVG Logo -->
                <a href="index.php" class="flex items-center gap-2.5 group shrink-0">
                    <div class="bg-white/15 p-1.5 rounded-xl border border-white/25 group-hover:bg-white/25 transition">
                        <svg class="w-8 h-8 text-white" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <rect x="3" y="3" width="34" height="34" rx="9" stroke="currentColor" stroke-width="2.8"/>
                            <path d="M12 14H28M20 14V28" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                            <circle cx="28" cy="26" r="3" fill="#38bdf8"/>
                        </svg>
                    </div>
                    <div class="leading-tight">
                        <span class="font-extrabold text-xl tracking-tight block">TECHSTORE.VN</span>
                        <span class="text-[11px] text-sky-100 hidden sm:block">Công nghệ chính hãng - Giá tốt mỗi ngày</span>
                    </div>
                </a>

                <!-- Category Dropdown Button -->
                <div class="relative" id="categoryWrapper">
                    <button type="button" id="categoryBtn" class="flex items-center gap-2 bg-white text-sky-600 hover:bg-sky-50 font-semibold px-4 py-2.5 rounded-full text-sm shadow-sm transition">
                        <i class="fa-solid fa-grid-2 fa-table-cells-large"></i>
                        <span>Danh mục</span>
                        <i class="fa-solid fa-chevron-down text-xs"></i>
                    </button>

                    <!-- Mega Menu Dropdown -->
                    <div id="megaMenu" class="hidden absolute left-0 mt-3 w-[92vw] max-w-4xl bg-white text-slate-800 rounded-2xl shadow-2xl border border-sky-100 overflow-hidden z-50">
                        <div class="grid grid-cols-1 md:grid-cols-12">
                            <div class="md:col-span-3 bg-sky-50/70 border-r border-sky-100 p-3 space-y-1 text-sm">
                                <a href="search.php?q=iPhone" class="flex items-center justify-between px-3 py-2 rounded-lg bg-white text-sky-600 font-semibold shadow-sm">
                                    <span><i class="fa-solid fa-mobile-screen w-5"></i> Điện thoại</span>
                                    <i class="fa-solid fa-angle-right text-xs"></i>
                                </a>
                                <a href="search.php?q=MacBook" class="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-white hover:text-sky-600 transition">
                                    <span><i class="fa-solid fa-laptop w-5"></i> Laptop</span>
                                    <i class="fa-solid fa-angle-right text-xs text-slate-400"></i>
                                </a>
                                <a href="search.php?q=Tablet" class="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-white hover:text-sky-600 transition">
                                    <span><i class="fa-solid fa-tablet-screen-button w-5"></i> Máy tính bảng</span>
                                    <i class="fa-solid fa-angle-right text-xs text-slate-400"></i>
                                </a>
                                <a href="search.php?q=Watch" class="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-white hover:text-sky-600 transition">
                                    <span><i class="fa-solid fa-clock w-5"></i> Đồng hồ thông minh</span>
                                    <i class="fa-solid fa-angle-right text-xs text-slate-400"></i>
                                </a>
                                <a href="search.php?q=Sony" class="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-white hover:text-sky-600 transition">
                                    <span><i class="fa-solid fa-headphones w-5"></i> Âm thanh</span>
                                    <i class="fa-solid fa-angle-right text-xs text-slate-400"></i>
                                </a>
                                <a href="search.php?q=Logitech" class="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-white hover:text-sky-600 transition">
                                    <span><i class="fa-solid fa-keyboard w-5"></i> Phụ kiện</span>
                                    <i class="fa-solid fa-angle-right text-xs text-slate-400"></i>
                                </a>
                            </div>
                            <div class="md:col-span-5 p-4 border-r border-slate-100">
                                <h4 class="text-xs font-bold uppercase tracking-wider text-sky-600 mb-3">Thương hiệu nổi bật</h4>
                                <div class="grid grid-cols-3 gap-2 text-xs font-semibold text-center mb-5">
                                    <a href="search.php?q=Apple" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">Apple</a>
                                    <a href="search.php?q=Samsung" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">Samsung</a>
                                    <a href="search.php?q=Xiaomi" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">Xiaomi</a>
                                    <a href="search.php?q=ASUS" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">ASUS</a>
                                    <a href="search.php?q=Sony" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">Sony</a>
                                    <a href="search.php?q=Logitech" class="py-2 px-2 border border-slate-200 rounded-lg hover:border-sky-500 hover:text-sky-600 transition">Logitech</a>
                                </div>
                                <h4 class="text-xs font-bold uppercase tracking-wider text-sky-600 mb-3">Mức giá phổ biến</h4>
                                <div class="flex flex-wrap gap-2 text-xs">
                                    <a href="search.php?q=Dưới+5+triệu" class="px-3 py-1.5 bg-slate-100 rounded-full hover:bg-sky-50 hover:text-sky-600 transition">Dưới 5 triệu</a>
                                    <a href="search.php?q=10+triệu" class="px-3 py-1.5 bg-slate-100 rounded-full hover:bg-sky-50 hover:text-sky-600 transition">Từ 5 - 15 triệu</a>
                                    <a href="search.php?q=Pro" class="px-3 py-1.5 bg-slate-100 rounded-full hover:bg-sky-50 hover:text-sky-600 transition">Trên 20 triệu</a>
                                </div>
                            </div>
                            <div class="md:col-span-4 p-4 bg-slate-50/50">
                                <h4 class="text-xs font-bold uppercase tracking-wider text-slate-700 mb-3">Sản phẩm hot</h4>
                                <div class="space-y-3">
                                    <a href="product_detail.php?id=1" class="flex items-center gap-3 p-2 bg-white rounded-xl border border-slate-100 hover:border-sky-400 transition">
                                        <img src="https://placehold.co/400x400/f8fafc/0f172a?text=iPhone+16+Pro+Max" alt="iPhone 16 Pro Max" class="w-12 h-12 rounded-lg object-cover">
                                        <div>
                                            <div class="text-xs font-semibold line-clamp-1">iPhone 16 Pro Max 256GB</div>
                                            <div class="text-xs font-bold text-sky-600 mt-0.5">32.990.000đ</div>
                                        </div>
                                    </a>
                                    <a href="product_detail.php?id=5" class="flex items-center gap-3 p-2 bg-white rounded-xl border border-slate-100 hover:border-sky-400 transition">
                                        <img src="https://placehold.co/400x400/f8fafc/0f172a?text=Galaxy+S25+Ultra" alt="Galaxy S25 Ultra" class="w-12 h-12 rounded-lg object-cover">
                                        <div>
                                            <div class="text-xs font-semibold line-clamp-1">Galaxy S25 Ultra 512GB</div>
                                            <div class="text-xs font-bold text-sky-600 mt-0.5">29.490.000đ</div>
                                        </div>
                                    </a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Search Form -->
                <form action="search.php" method="GET" class="flex-1 min-w-[240px] max-w-xl order-last lg:order-none w-full lg:w-auto">
                    <div class="relative flex items-center bg-white rounded-full shadow-sm overflow-hidden">
                        <input type="text" name="q" placeholder="Hôm nay bạn muốn tìm kiếm gì?" class="w-full pl-5 pr-12 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:outline-none">
                        <button type="submit" aria-label="Tìm kiếm" class="absolute right-1.5 bg-sky-50 hover:bg-sky-500 hover:text-white text-sky-600 w-9 h-9 rounded-full flex items-center justify-center transition">
                            <i class="fa-solid fa-magnifying-glass text-sm"></i>
                        </button>
                    </div>
                </form>

                <!-- Right Actions -->
                <div class="flex items-center gap-2 sm:gap-3">
                    <a href="comment.php" title="Đánh giá khách hàng" class="hidden sm:flex w-10 h-10 rounded-full bg-white text-sky-600 hover:bg-sky-50 items-center justify-center shadow-sm transition">
                        <i class="fa-regular fa-bell"></i>
                    </a>
                    <a href="login.php" class="flex items-center gap-2 bg-white text-sky-600 hover:bg-sky-50 px-3.5 py-2.5 rounded-full text-sm font-semibold shadow-sm transition">
                        <i class="fa-regular fa-user"></i>
                        <span class="hidden md:inline">Đăng nhập</span>
                    </a>
                    <a href="cart.php" class="flex items-center gap-2 bg-white text-sky-600 hover:bg-sky-50 px-4 py-2.5 rounded-full text-sm font-semibold shadow-sm transition">
                        <i class="fa-solid fa-cart-shopping"></i>
                        <span class="hidden sm:inline">Giỏ hàng</span>
                    </a>
                </div>
            </div>

            <!-- Trending Tags -->
            <div class="hidden md:flex items-center justify-center gap-5 text-xs text-sky-100 mt-2 pt-1">
                <a href="search.php?q=iPhone+16+Pro+Max" class="hover:text-white transition">iPhone 16 Pro Max</a>
                <a href="search.php?q=Galaxy+S25+Ultra" class="hover:text-white transition">Galaxy S25 Ultra</a>
                <a href="search.php?q=MacBook+Pro+M4" class="hover:text-white transition">MacBook Pro M4</a>
                <a href="search.php?q=Sony+WH-1000XM5" class="hover:text-white transition">Sony WH-1000XM5</a>
                <a href="search.php?q=Apple+Watch+S10" class="hover:text-white transition">Apple Watch S10</a>
            </div>
        </div>
    </header>

    <!-- Sub-utility Bar -->
    <div class="bg-white border-b border-sky-100 text-xs text-slate-600">
        <div class="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
            <div class="flex items-center gap-2">
                <i class="fa-solid fa-rotate text-sky-600"></i>
                <span>Thu cũ giá tốt - Lên đời tiết kiệm đến <strong class="text-sky-600">5 triệu</strong></span>
            </div>
            <div class="flex flex-wrap items-center gap-4 sm:gap-6">
                <a href="cart.php" class="hover:text-sky-600 transition flex items-center gap-1.5"><i class="fa-solid fa-box-open text-sky-600"></i> Tra cứu đơn hàng</a>
                <a href="comment.php" class="hover:text-sky-600 transition flex items-center gap-1.5"><i class="fa-regular fa-comments text-sky-600"></i> Đánh giá sản phẩm</a>
                <span class="flex items-center gap-1.5"><i class="fa-solid fa-phone text-sky-600"></i> Hotline: <strong class="text-sky-600">1900.8866</strong></span>
                <a href="register.php" class="hover:text-sky-600 transition hidden sm:flex items-center gap-1.5"><i class="fa-solid fa-user-plus text-sky-600"></i> Đăng ký thành viên</a>
            </div>
        </div>
    </div>

    <main class="flex-1 max-w-7xl w-full mx-auto px-4 py-6 space-y-8">

        <!-- Hero Promo Banner -->
        <section class="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div class="lg:col-span-8 bg-gradient-to-br from-sky-700 via-sky-600 to-sky-500 rounded-2xl p-6 sm:p-8 text-white shadow-lg relative overflow-hidden flex flex-col justify-between min-h-[260px]">
                <div class="absolute -right-12 -top-12 w-56 h-56 bg-white/10 rounded-full blur-2xl"></div>
                <div class="relative z-10 max-w-lg">
                    <span class="inline-flex items-center gap-1.5 bg-white/20 backdrop-blur-sm text-white text-xs font-semibold px-3 py-1 rounded-full mb-3">
                        <i class="fa-solid fa-bolt text-amber-300"></i> TUẦN LỄ CÔNG NGHỆ TECHSTORE
                    </span>
                    <h1 class="text-2xl sm:text-4xl font-extrabold leading-tight mb-3">Nâng tầm trải nghiệm công nghệ đỉnh cao</h1>
                    <p class="text-sky-100 text-sm sm:text-base mb-5">Giảm ngay đến 30% cho Flagship Phone, MacBook M4 & Phụ kiện chính hãng. Trả góp 0% lãi suất.</p>
                    <div class="flex flex-wrap gap-3">
                        <a href="product_detail.php?id=1" class="bg-white text-sky-600 hover:bg-sky-50 font-bold px-5 py-2.5 rounded-xl text-sm shadow transition">Mua ngay hôm nay</a>
                        <a href="search.php?q=Pro" class="bg-sky-800/50 hover:bg-sky-800/70 border border-white/30 text-white font-semibold px-5 py-2.5 rounded-xl text-sm transition">Khám phá ưu đãi</a>
                    </div>
                </div>
            </div>
            <div class="lg:col-span-4 grid grid-cols-2 lg:grid-cols-1 gap-4">
                <a href="product_detail.php?id=2" class="bg-white rounded-2xl p-4 border border-sky-100 shadow-sm hover:shadow-md hover:border-sky-300 transition flex items-center gap-4">
                    <img src="https://placehold.co/400x400/f8fafc/0f172a?text=MacBook+Pro+M4" alt="MacBook Pro M4" class="w-20 h-20 rounded-xl object-cover shrink-0">
                    <div>
                        <span class="text-[11px] font-bold text-sky-600 bg-sky-50 px-2 py-0.5 rounded-md">MỚI RA MẮT</span>
                        <h3 class="font-bold text-sm mt-1">MacBook Pro M4</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Ưu đãi SV giảm thêm 1.5Tr</p>
                        <p class="text-sm font-bold text-red-600 mt-1">39.990.000đ</p>
                    </div>
                </a>
                <a href="product_detail.php?id=3" class="bg-white rounded-2xl p-4 border border-sky-100 shadow-sm hover:shadow-md hover:border-sky-300 transition flex items-center gap-4">
                    <img src="https://placehold.co/400x400/f8fafc/0f172a?text=Sony+WH-1000XM5" alt="Sony WH-1000XM5" class="w-20 h-20 rounded-xl object-cover shrink-0">
                    <div>
                        <span class="text-[11px] font-bold text-orange-600 bg-orange-50 px-2 py-0.5 rounded-md">HOT DEAL -18%</span>
                        <h3 class="font-bold text-sm mt-1">Sony WH-1000XM5</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Chống ồn chủ động AI</p>
                        <p class="text-sm font-bold text-red-600 mt-1">6.990.000đ</p>
                    </div>
                </a>
            </div>
        </section>

        <!-- Flash Sale Box (Inspired by Screenshot 1) -->
        <section class="bg-gradient-to-b from-slate-900 via-sky-950 to-slate-900 rounded-3xl p-4 sm:p-6 shadow-xl">
            <div class="bg-white rounded-2xl p-4 sm:p-6">
                <!-- Category Filter Pills -->
                <div class="flex flex-wrap items-center gap-2 mb-5">
                    <button type="button" data-filter="all" class="tab-btn px-4 py-1.5 rounded-full text-sm font-semibold bg-sky-600 text-white shadow-sm transition">Tất cả Flash Sale</button>
                    <button type="button" data-filter="phone" class="tab-btn px-4 py-1.5 rounded-full text-sm font-medium border border-sky-200 text-sky-600 hover:bg-sky-50 transition">Điện thoại</button>
                    <button type="button" data-filter="laptop" class="tab-btn px-4 py-1.5 rounded-full text-sm font-medium border border-sky-200 text-sky-600 hover:bg-sky-50 transition">Laptop</button>
                    <button type="button" data-filter="audio" class="tab-btn px-4 py-1.5 rounded-full text-sm font-medium border border-sky-200 text-sky-600 hover:bg-sky-50 transition">Âm thanh</button>
                    <button type="button" data-filter="watch" class="tab-btn px-4 py-1.5 rounded-full text-sm font-medium border border-sky-200 text-sky-600 hover:bg-sky-50 transition">Đồng hồ</button>
                </div>

                <!-- Countdown Bar -->
                <div class="bg-slate-100 rounded-xl flex flex-wrap items-center justify-between gap-4 mb-6 overflow-hidden pr-4">
                    <div class="bg-gradient-to-r from-orange-500 to-amber-500 text-white px-6 py-3 rounded-xl flex items-center gap-4">
                        <div>
                            <div class="text-xs font-bold uppercase tracking-wider opacity-90"><i class="fa-solid fa-bolt mr-1"></i>Đang diễn ra</div>
                        </div>
                        <div class="flex items-center gap-1.5 font-mono font-bold text-slate-900">
                            <span id="fs-hours" class="bg-white px-2.5 py-1 rounded-md shadow-sm">00</span>
                            <span class="text-white">:</span>
                            <span id="fs-mins" class="bg-white px-2.5 py-1 rounded-md shadow-sm">54</span>
                            <span class="text-white">:</span>
                            <span id="fs-secs" class="bg-white px-2.5 py-1 rounded-md shadow-sm">55</span>
                        </div>
                    </div>
                    <p class="text-xs sm:text-sm text-slate-600 font-medium pl-4 pb-2 sm:pb-0">
                        <i class="fa-solid fa-truck-fast text-sky-600 mr-1.5"></i>Miễn phí giao hàng hỏa tốc toàn quốc cho đơn từ 500.000đ
                    </p>
                </div>

                <!-- Flash Sale Grid -->
                <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4" id="flashSaleGrid">
                    <?php foreach ($flash_sales as $fs): ?>
                        <a href="product_detail.php?id=<?= $fs['id'] ?>" data-category="<?= $fs['category'] ?>" class="flash-card group border border-slate-200 rounded-2xl p-3.5 hover:border-sky-400 hover:shadow-lg transition flex flex-col justify-between bg-white">
                            <div>
                                <div class="aspect-square bg-slate-50 rounded-xl overflow-hidden mb-3 flex items-center justify-center">
                                    <img src="<?= $fs['img'] ?>" alt="<?= $fs['name'] ?>" class="w-full h-full object-cover group-hover:scale-105 transition duration-300">
                                </div>
                                <span class="inline-flex items-center gap-1 bg-red-600 text-white text-[11px] font-bold px-2.5 py-0.5 rounded-full mb-2">
                                    <i class="fa-solid fa-bolt text-amber-300"></i> <?= $fs['slots'] ?>
                                </span>
                                <div class="flex items-stretch rounded-lg overflow-hidden mb-2.5 shadow-sm">
                                    <div class="bg-red-600 text-white px-2.5 py-1.5 flex-1">
                                        <div class="font-extrabold text-sm leading-none"><?= $fs['price'] ?></div>
                                        <div class="text-[11px] line-through opacity-80 mt-0.5"><?= $fs['old_price'] ?></div>
                                    </div>
                                    <div class="bg-amber-300 text-red-700 font-extrabold text-xs px-2 flex items-center justify-center">
                                        <?= $fs['discount'] ?>
                                    </div>
                                </div>
                                <h3 class="font-semibold text-sm text-slate-800 group-hover:text-sky-600 transition line-clamp-2"><?= $fs['name'] ?></h3>
                                <p class="text-xs text-slate-500 mt-1"><?= $fs['specs'] ?></p>
                            </div>
                        </a>
                    <?php endforeach; ?>
                </div>
            </div>
        </section>

        <!-- Featured Product Catalog -->
        <section>
            <div class="flex flex-wrap items-center justify-between gap-3 mb-5">
                <div>
                    <h2 class="text-xl sm:text-2xl font-extrabold text-slate-900 flex items-center gap-2">
                        <span class="w-1.5 h-7 bg-sky-600 rounded-full inline-block"></span>
                        Sản Phẩm Công Nghệ Nổi Bật
                    </h2>
                    <p class="text-sm text-slate-500 mt-0.5">Cam kết chính hãng 100% - Bảo hành 12 tháng tại TechStore</p>
                </div>
                <a href="search.php?q=Pro" class="text-sm font-semibold text-sky-600 hover:text-sky-500 flex items-center gap-1">
                    Xem tất cả <i class="fa-solid fa-arrow-right text-xs"></i>
                </a>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                <?php foreach ($products as $p): ?>
                    <div class="bg-white rounded-2xl border border-sky-100 p-4 shadow-sm hover:shadow-xl hover:-translate-y-1 transition duration-300 flex flex-col justify-between group">
                        <div>
                            <div class="relative aspect-square rounded-xl bg-slate-50 overflow-hidden mb-3">
                                <span class="absolute top-2.5 left-2.5 z-10 bg-sky-600 text-white text-[11px] font-bold px-2.5 py-1 rounded-lg shadow-sm">
                                    <?= $p['discount'] ?>
                                </span>
                                <a href="product_detail.php?id=<?= $p['id'] ?>">
                                    <img src="<?= $p['img'] ?>" alt="<?= $p['name'] ?>" class="w-full h-full object-cover group-hover:scale-105 transition duration-300">
                                </a>
                            </div>
                            <a href="product_detail.php?id=<?= $p['id'] ?>" class="font-bold text-slate-800 hover:text-sky-600 transition line-clamp-2 text-[15px] min-h-[42px]">
                                <?= $p['name'] ?>
                            </a>
                            <p class="text-xs text-slate-500 bg-sky-50 text-sky-700 px-2.5 py-1 rounded-md mt-2 inline-block font-medium">
                                <?= $p['specs'] ?>
                            </p>
                        </div>
                        <div class="mt-4 pt-3 border-t border-slate-100">
                            <div class="flex items-baseline gap-2 mb-3">
                                <span class="text-lg font-extrabold text-red-600"><?= $p['price'] ?></span>
                                <span class="text-xs text-slate-400 line-through"><?= $p['old_price'] ?></span>
                            </div>
                            <div class="flex items-center justify-between text-xs text-slate-500 mb-3">
                                <span class="flex items-center gap-1 text-amber-500 font-semibold">
                                    <i class="fa-solid fa-star"></i> <?= $p['rating'] ?> <span class="text-slate-400 font-normal">(<?= $p['reviews'] ?>)</span>
                                </span>
                                <span class="text-emerald-600 font-medium"><i class="fa-solid fa-check-circle"></i> Sẵn hàng</span>
                            </div>
                            <a href="product_detail.php?id=<?= $p['id'] ?>" class="w-full block text-center bg-sky-600 hover:bg-sky-500 text-white font-semibold py-2.5 rounded-xl text-sm transition shadow-sm">
                                Xem chi tiết
                            </a>
                        </div>
                    </div>
                <?php endforeach; ?>
            </div>
        </section>

        <!-- Trust Badges -->
        <section class="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="bg-white rounded-2xl p-4 border border-sky-100 flex items-center gap-3.5 shadow-sm">
                <div class="w-11 h-11 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center text-lg shrink-0"><i class="fa-solid fa-shield-halved"></i></div>
                <div>
                    <div class="font-bold text-sm">Chính hãng 100%</div>
                    <div class="text-xs text-slate-500">Bảo hành ủy quyền toàn quốc</div>
                </div>
            </div>
            <div class="bg-white rounded-2xl p-4 border border-sky-100 flex items-center gap-3.5 shadow-sm">
                <div class="w-11 h-11 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center text-lg shrink-0"><i class="fa-solid fa-truck-fast"></i></div>
                <div>
                    <div class="font-bold text-sm">Giao nhanh 2 giờ</div>
                    <div class="text-xs text-slate-500">Miễn phí nội thành HN & HCM</div>
                </div>
            </div>
            <div class="bg-white rounded-2xl p-4 border border-sky-100 flex items-center gap-3.5 shadow-sm">
                <div class="w-11 h-11 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center text-lg shrink-0"><i class="fa-solid fa-arrows-rotate"></i></div>
                <div>
                    <div class="font-bold text-sm">Lỗi 1 đổi 1 - 30 ngày</div>
                    <div class="text-xs text-slate-500">Thủ tục nhanh gọn minh bạch</div>
                </div>
            </div>
            <div class="bg-white rounded-2xl p-4 border border-sky-100 flex items-center gap-3.5 shadow-sm">
                <div class="w-11 h-11 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center text-lg shrink-0"><i class="fa-regular fa-credit-card"></i></div>
                <div>
                    <div class="font-bold text-sm">Trả góp 0% lãi suất</div>
                    <div class="text-xs text-slate-500">Duyệt hồ sơ trong 5 phút</div>
                </div>
            </div>
        </section>

    </main>

    <!-- Footer -->
    <footer class="bg-sky-700 text-sky-100 mt-12">
        <div class="max-w-7xl mx-auto px-4 py-10 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8 text-sm">
            <div>
                <div class="flex items-center gap-2 text-white font-extrabold text-lg mb-3">
                    <svg class="w-7 h-7" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect x="3" y="3" width="34" height="34" rx="9" stroke="currentColor" stroke-width="2.8"/>
                        <path d="M12 14H28M20 14V28" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
                        <circle cx="28" cy="26" r="3" fill="#38bdf8"/>
                    </svg>
                    TECHSTORE.VN
                </div>
                <p class="text-sky-100/80 text-xs leading-relaxed mb-3">
                    Hệ thống bán lẻ thiết bị công nghệ, điện thoại, laptop và phụ kiện chính hãng hàng đầu Việt Nam.
                </p>
                <p class="text-xs"><i class="fa-solid fa-phone mr-2"></i>Hotline: <strong class="text-white">1900.8866</strong> (8:00 - 21:30)</p>
                <p class="text-xs mt-1"><i class="fa-regular fa-envelope mr-2"></i>cskh@techstore.vn</p>
            </div>
            <div>
                <h4 class="font-bold text-white mb-3">Hệ thống Showroom</h4>
                <ul class="space-y-2 text-xs text-sky-100/90">
                    <li><i class="fa-solid fa-location-dot mr-1.5"></i> 128 Thái Hà, Đống Đa, Hà Nội</li>
                    <li><i class="fa-solid fa-location-dot mr-1.5"></i> 356 Cầu Giấy, Cầu Giấy, Hà Nội</li>
                    <li><i class="fa-solid fa-location-dot mr-1.5"></i> 245 Nguyễn Thị Minh Khai, Q.1, TP.HCM</li>
                    <li><i class="fa-solid fa-location-dot mr-1.5"></i> 78 Võ Văn Ngân, Thủ Đức, TP.HCM</li>
                </ul>
            </div>
            <div>
                <h4 class="font-bold text-white mb-3">Hỗ trợ khách hàng</h4>
                <ul class="space-y-2 text-xs">
                    <li><a href="cart.php" class="hover:text-white transition">Tra cứu trạng thái đơn hàng</a></li>
                    <li><a href="search.php" class="hover:text-white transition">Tìm kiếm sản phẩm</a></li>
                    <li><a href="comment.php" class="hover:text-white transition">Đánh giá & Góp ý dịch vụ</a></li>
                    <li><a href="register.php" class="hover:text-white transition">Đăng ký khách hàng thân thiết</a></li>
                </ul>
            </div>
            <div>
                <h4 class="font-bold text-white mb-3">Thanh toán & Kết nối</h4>
                <div class="flex flex-wrap gap-2 mb-4">
                    <span class="bg-white/15 px-3 py-1 rounded text-xs font-semibold text-white">VISA</span>
                    <span class="bg-white/15 px-3 py-1 rounded text-xs font-semibold text-white">MasterCard</span>
                    <span class="bg-white/15 px-3 py-1 rounded text-xs font-semibold text-white">VNPAY-QR</span>
                    <span class="bg-white/15 px-3 py-1 rounded text-xs font-semibold text-white">MoMo</span>
                </div>
                <div class="flex items-center gap-3 text-lg">
                    <a href="#" class="hover:text-white transition"><i class="fa-brands fa-facebook"></i></a>
                    <a href="#" class="hover:text-white transition"><i class="fa-brands fa-youtube"></i></a>
                    <a href="#" class="hover:text-white transition"><i class="fa-brands fa-tiktok"></i></a>
                </div>
            </div>
        </div>
        <div class="bg-sky-800/80 text-center py-3 text-xs text-sky-200 px-4">
            © 2026 Công ty Cổ phần Thương mại TechStore Việt Nam. MST: 0109988776.
        </div>
    </footer>

    <!-- Floating Chat Button -->
    <a href="comment.php" class="fixed bottom-5 right-5 z-40 bg-sky-600 hover:bg-sky-500 text-white font-semibold px-4 py-3 rounded-full shadow-lg flex items-center gap-2 transition">
        <i class="fa-regular fa-comment-dots text-lg"></i>
        <span class="text-sm hidden sm:inline">Chat ngay</span>
    </a>

    <script>
        // Mega-menu toggle
        const catBtn = document.getElementById('categoryBtn');
        const megaMenu = document.getElementById('megaMenu');
        catBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            megaMenu.classList.toggle('hidden');
        });
        document.addEventListener('click', (e) => {
            if (!document.getElementById('categoryWrapper').contains(e.target)) {
                megaMenu.classList.add('hidden');
            }
        });

        // Flash Sale Category Tabs
        const tabBtns = document.querySelectorAll('.tab-btn');
        const flashCards = document.querySelectorAll('.flash-card');
        tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                tabBtns.forEach(b => {
                    b.classList.remove('bg-sky-600', 'text-white', 'shadow-sm');
                    b.classList.add('border', 'border-sky-200', 'text-sky-600');
                });
                btn.classList.add('bg-sky-600', 'text-white', 'shadow-sm');
                btn.classList.remove('border', 'border-sky-200', 'text-sky-600');

                const filter = btn.dataset.filter;
                flashCards.forEach(card => {
                    if (filter === 'all' || card.dataset.category === filter) {
                        card.classList.remove('hidden');
                    } else {
                        card.classList.add('hidden');
                    }
                });
            });
        });

        // Live Countdown Timer
        let totalSeconds = 54 * 60 + 55;
        setInterval(() => {
            if (totalSeconds <= 0) totalSeconds = 54 * 60 + 55;
            totalSeconds--;
            const h = String(Math.floor(totalSeconds / 3600)).padStart(2, '0');
            const m = String(Math.floor((totalSeconds % 3600) / 60)).padStart(2, '0');
            const s = String(totalSeconds % 60).padStart(2, '0');
            document.getElementById('fs-hours').textContent = h;
            document.getElementById('fs-mins').textContent = m;
            document.getElementById('fs-secs').textContent = s;
        }, 1000);
    </script>
</body>
</html>
