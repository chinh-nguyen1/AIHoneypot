<article class="store-card">
    <div class="store-art store-art--<?= $product['tone'] ?>" aria-hidden="true"><i></i></div>
    <div class="store-card-content">
        <p class="store-category"><?= $product['category'] ?></p>
        <h3><a href="product_detail.php?id=<?= $id ?>"><?= $product['name'] ?></a></h3>
        <p class="store-price"><?= number_format($product['price'], 0, ',', '.') ?> ₫</p>
        <a class="store-card-link" href="product_detail.php?id=<?= $id ?>">Xem sản phẩm <span aria-hidden="true">→</span></a>
    </div>
</article>
