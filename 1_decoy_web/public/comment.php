<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

// Tải danh sách bình luận đã lưu từ file JSON
$comments_file = '../logs/comments.json';
$comments = [];
if (is_file($comments_file)) {
    $comments_json = file_get_contents($comments_file);
    if ($comments_json === false) {
        error_log('AI-WebHoneypot could not read the comments file: ' . $comments_file);
    } else {
        $decoded_comments = json_decode($comments_json, true);
        if (is_array($decoded_comments)) {
            $comments = $decoded_comments;
        } elseif (json_last_error() !== JSON_ERROR_NONE) {
            error_log('AI-WebHoneypot comments file contains invalid JSON: ' . $comments_file);
        } else {
            error_log('AI-WebHoneypot comments file does not contain a JSON array: ' . $comments_file);
        }
    }
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $author = $_POST['author'] ?? 'Khách';
    $content = $_POST['content'] ?? '';

    // Keep the original value for honeypot analysis; escape it only when rendered.
    if (!empty($content)) {
        $comments[] = ['author' => $author, 'content' => $content, 'time' => date('H:i d/m/Y')];
        file_put_contents($comments_file, json_encode($comments));
    }
}

function honeypot_escape_comment_output($value): string
{
    if (!is_scalar($value)) {
        return '';
    }

    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore - Đánh giá & Bình luận sản phẩm</title>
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
                <a href="cart.php" class="bg-white text-sky-600 hover:bg-sky-50 px-4 py-2 rounded-full text-sm font-semibold shadow-sm transition flex items-center gap-1.5">
                    <i class="fa-solid fa-cart-shopping"></i><span class="hidden sm:inline">Giỏ hàng</span>
                </a>
            </div>
        </div>
    </header>

    <main class="flex-1 max-w-4xl w-full mx-auto px-4 py-8">
        <div class="bg-white rounded-3xl border border-sky-100 shadow-sm p-6 sm:p-8 space-y-8">
            <!-- Review Header & Rating Summary -->
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-100">
                <div>
                    <h1 class="text-2xl font-extrabold text-slate-900 flex items-center gap-2.5">
                        <span class="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center"><i class="fa-regular fa-comments"></i></span>
                        Đánh giá & Bình luận sản phẩm
                    </h1>
                    <p class="text-sm text-slate-500 mt-1">Chia sẻ cảm nhận thực tế của bạn về sản phẩm và dịch vụ tại TechStore.</p>
                </div>
                <div class="bg-sky-50 border border-sky-100 rounded-2xl px-5 py-3 text-center shrink-0">
                    <div class="text-2xl font-extrabold text-sky-600">4.9 / 5 <i class="fa-solid fa-star text-amber-400 text-lg"></i></div>
                    <div class="text-xs text-slate-500 font-medium"><?= count($comments) ?> lượt đánh giá</div>
                </div>
            </div>

            <!-- Comment Form -->
            <form method="POST" class="bg-sky-50/50 border border-sky-100 rounded-2xl p-5 space-y-4">
                <h2 class="text-sm font-bold uppercase tracking-wide text-sky-700">Gửi đánh giá của bạn</h2>
                <div>
                    <label class="block text-xs font-semibold text-slate-600 mb-1.5">Tên của bạn</label>
                    <input type="text" name="author" placeholder="Nhập họ tên của bạn" class="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100" required>
                </div>
                <div>
                    <label class="block text-xs font-semibold text-slate-600 mb-1.5">Nội dung đánh giá</label>
                    <textarea name="content" rows="4" placeholder="Viết đánh giá của bạn (VD: Sản phẩm chính hãng, giao hàng rất nhanh...)" class="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-sm focus:outline-none focus:border-sky-600 focus:ring-2 focus:ring-sky-100" required></textarea>
                </div>
                <div class="flex flex-wrap items-center justify-between gap-3">
                    <a href="product_detail.php?id=1" class="text-sm text-sky-600 hover:underline font-medium"><i class="fa-solid fa-arrow-left mr-1"></i>Quay lại sản phẩm</a>
                    <button type="submit" class="bg-sky-600 hover:bg-sky-500 text-white font-bold px-6 py-2.5 rounded-xl text-sm shadow-sm transition flex items-center gap-2">
                        <i class="fa-regular fa-paper-plane"></i> Gửi đánh giá
                    </button>
                </div>
            </form>

            <!-- Comments List -->
            <div>
                <h3 class="text-lg font-extrabold text-slate-900 mb-4">Khách hàng nói gì:</h3>
                <?php if (!empty($comments)): ?>
                    <div class="space-y-3">
                        <?php foreach (array_reverse($comments) as $c): ?>
                            <div class="bg-slate-50 border border-slate-200 border-l-4 border-l-sky-600 rounded-xl p-4">
                                <div class="flex items-center justify-between gap-2 mb-1.5">
                                    <div class="flex items-center gap-2">
                                        <span class="w-7 h-7 rounded-full bg-sky-600 text-white text-xs font-bold flex items-center justify-center">
                                            <i class="fa-regular fa-user"></i>
                                        </span>
                                        <b class="text-slate-900 text-sm"><?= honeypot_escape_comment_output($c['author'] ?? '') ?></b>
                                        <span class="text-[11px] bg-emerald-100 text-emerald-700 font-semibold px-2 py-0.5 rounded-full"><i class="fa-solid fa-check mr-0.5"></i>Đã mua hàng</span>
                                    </div>
                                    <small class="text-xs text-slate-400"><?= honeypot_escape_comment_output($c['time'] ?? '') ?></small>
                                </div>
                                <p class="text-sm text-slate-700 pl-9"><?= honeypot_escape_comment_output($c['content'] ?? '') ?></p>
                            </div>
                        <?php endforeach; ?>
                    </div>
                <?php else: ?>
                    <div class="text-center py-8 text-slate-400 text-sm border border-dashed border-slate-200 rounded-2xl">
                        Chưa có bình luận nào. Hãy là người đầu tiên đánh giá!
                    </div>
                <?php endif; ?>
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
