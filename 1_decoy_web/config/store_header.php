<?php $storePage = basename($_SERVER['SCRIPT_NAME'] ?? ''); ?>
<header class="store-header">
    <div class="store-header-content">
        <a class="store-brand" href="index.php"><span aria-hidden="true">T</span> TechStore</a>
        <form action="search.php" method="get" class="store-search store-header-search" aria-label="Tìm kiếm cửa hàng">
            <input name="q" type="search" aria-label="Tên sản phẩm" placeholder="Hôm nay bạn muốn tìm gì?">
            <button type="submit">Tìm kiếm</button>
        </form>
        <nav aria-label="Điều hướng cửa hàng">
            <?php foreach (['index.php' => 'Sản phẩm', 'comment.php' => 'Đánh giá', 'cart.php' => 'Giỏ hàng', 'login.php' => 'Đăng nhập', 'register.php' => 'Đăng ký'] as $path => $label): ?>
                <a href="<?= $path ?>"<?= $path === $storePage ? ' aria-current="page"' : '' ?>><?= $label ?></a>
            <?php endforeach; ?>
        </nav>
    </div>
</header>
