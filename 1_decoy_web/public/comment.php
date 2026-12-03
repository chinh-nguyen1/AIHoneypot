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
    <title>TechStore - Đánh Giá Sản Phẩm</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <h1 class="store-page-title">Đánh giá sản phẩm</h1>
        <div class="store-columns store-columns--reviews">
            <section class="store-panel">
                <h2>Gửi đánh giá của bạn</h2>
                <form method="POST" class="store-fields">
                    <label for="author">Họ và tên</label>
                    <input id="author" type="text" name="author" autocomplete="name" required>
                    <label for="content">Nội dung đánh giá</label>
                    <textarea id="content" name="content" rows="5" required></textarea>
                    <button type="submit">Gửi đánh giá</button>
                </form>
            </section>
            <section class="store-panel">
                <h2>Khách hàng nói gì</h2>
                <?php if (!empty($comments)): ?>
                    <?php foreach (array_reverse($comments) as $c): ?>
                        <article class="store-review">
                            <strong><?= honeypot_escape_comment_output($c['author'] ?? '') ?></strong>
                            <small><?= honeypot_escape_comment_output($c['time'] ?? '') ?></small>
                            <p><?= honeypot_escape_comment_output($c['content'] ?? '') ?></p>
                        </article>
                    <?php endforeach; ?>
                <?php else: ?>
                    <p class="store-muted">Chưa có đánh giá nào.</p>
                <?php endif; ?>
            </section>
        </div>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
