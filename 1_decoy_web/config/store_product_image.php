<?php

function store_product_image(array $product, bool $lazy = true): void
{
    $escape = static fn ($value) => htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    ?>
    <div class="store-art store-art--photo store-art--<?= $escape($product['tone']) ?>">
        <img src="<?= $escape($product['image']) ?>"
             alt="<?= $escape($product['image_alt']) ?>"
             width="<?= (int) $product['image_width'] ?>"
             height="<?= (int) $product['image_height'] ?>"
             loading="<?= $lazy ? 'lazy' : 'eager' ?>" decoding="async">
    </div>
    <?php
}
