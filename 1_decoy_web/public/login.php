<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = $_POST['username'] ?? '';
    $password = $_POST['password'] ?? '';

    // CỐ Ý KHÔNG FILTER ĐỂ TẠO BẪY SQLi
    $sql = "SELECT * FROM raw_logs WHERE raw_payload = '$username'";
    $result = $conn->query($sql);
    
    $message = 'Tài khoản hoặc mật khẩu không chính xác.';
}
?>
<!DOCTYPE html>
<html lang="vi">
<head><meta charset="UTF-8"><title>TechStore - Đăng nhập</title><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <div class="store-panel store-form-panel">
            <h1>Đăng nhập TechStore</h1>
            <?php if ($message !== ''): ?><p class="store-notice store-notice--error" role="alert"><?= $message ?></p><?php endif; ?>
            <form method="POST" class="store-fields">
                <label for="username">Tên đăng nhập hoặc email</label>
                <input id="username" type="text" name="username" autocomplete="username" required>
                <label for="password">Mật khẩu</label>
                <input id="password" type="password" name="password" autocomplete="current-password" required>
                <button type="submit">Đăng nhập</button>
            </form>
            <p class="store-form-links">Chưa có tài khoản? <a href="register.php">Đăng ký ngay</a></p>
        </div>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
