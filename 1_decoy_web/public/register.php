<?php
require_once __DIR__ . '/../config/request_logger.php';
honeypot_log_http_request();

require_once '../config/db.php';

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $fullname = $_POST['fullname'] ?? '';
    $email = $_POST['email'] ?? '';
    $password = $_POST['password'] ?? '';

    $message = 'Đăng ký tài khoản thành công!';
}
?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>TechStore - Đăng Ký Tài Khoản</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="store.css?v=<?= filemtime(__DIR__ . '/store.css') ?>">
</head>
<body class="store">
    <?php require __DIR__ . '/../config/store_header.php'; ?>
    <main class="store-container">
        <div class="store-panel store-form-panel">
            <h1>Tạo tài khoản TechStore</h1>
            <?php if ($message !== ''): ?><p class="store-notice" role="status"><?= $message ?> <a href="login.php">Đăng nhập ngay</a></p><?php endif; ?>
            <form method="POST" class="store-fields">
                <label for="fullname">Họ và tên</label>
                <input id="fullname" type="text" name="fullname" autocomplete="name" required>
                <label for="email">Địa chỉ email</label>
                <input id="email" type="email" name="email" autocomplete="email" required>
                <label for="password">Mật khẩu</label>
                <input id="password" type="password" name="password" autocomplete="new-password" required>
                <button type="submit">Đăng ký</button>
            </form>
            <p class="store-form-links">Đã có tài khoản? <a href="login.php">Đăng nhập</a></p>
        </div>
    </main>
    <?php require __DIR__ . '/../config/store_footer.php'; ?>
</body>
</html>
