(() => {
  const storageKey = "techstore.basket";
  const catalog = document.querySelector("[data-catalog]");
  const add = document.querySelector("[data-add-product]");
  const list = document.querySelector("[data-basket-items]");
  const status = document.querySelector("[data-basket-status]");
  const variant = document.querySelector("[data-product-variant]");
  const color = document.querySelector("[data-product-color]");
  const price = document.querySelector("[data-product-price]");
  const currency = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });
  let basket = {};

  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
    if (saved && typeof saved === "object" && !Array.isArray(saved)) basket = saved;
  } catch {
    basket = {};
  }

  function update(id, change) {
    const quantity = Number.isInteger(basket[id]) && basket[id] > 0 ? basket[id] : 0;
    const next = Math.max(0, Math.min(99, quantity + change));
    if (next) basket[id] = next;
    else delete basket[id];

    try {
      localStorage.setItem(storageKey, JSON.stringify(basket));
      return true;
    } catch {
      if (quantity) basket[id] = quantity;
      else delete basket[id];
      return false;
    }
  }

  if (add) {
    variant?.addEventListener("change", () => {
      price.textContent = currency.format(Number(variant.selectedOptions[0].dataset.price));
    });
    add.addEventListener("click", () => {
      const productId = add.dataset.addProduct;
      const key = variant && color ? [productId, variant.value, color.value].join(":") : productId;
      status.textContent = update(key, 1)
        ? "Đã cập nhật giỏ hàng."
        : "Trình duyệt không lưu được giỏ hàng.";
    });
  }

  if (!catalog || !list) return;
  const products = JSON.parse(catalog.textContent);
  const total = document.querySelector("[data-basket-total]");

  function render() {
    list.replaceChildren();
    let subtotal = 0;
    for (const [key, quantity] of Object.entries(basket).sort(([left], [right]) => left.localeCompare(right, "vi", { numeric: true }))) {
      const match = /^(\d+)(?::([A-Z0-9]+):(\d+))?$/.exec(key);
      if (!match) continue;
      const [, id, capacity, colorIndex] = match;
      const product = products[id];
      if (!product) continue;
      if (!Number.isInteger(quantity) || quantity < 1 || quantity > 99) continue;
      const itemPrice = capacity ? product.variants?.[capacity] : product.price;
      const itemColor = capacity ? product.colors?.[colorIndex] : null;
      if (!Number.isInteger(itemPrice) || (capacity && typeof itemColor !== "string")) continue;
      const name = capacity ? [product.name, capacity, itemColor].join(" · ") : product.name;
      subtotal += quantity * itemPrice;
      const row = document.createElement("li");
      const image = document.createElement("img");
      image.className = "store-basket-image";
      image.src = product.image;
      image.alt = "";
      image.width = 72;
      image.height = 72;
      image.loading = "lazy";
      const link = document.createElement("a");
      link.href = "product_detail.php?id=" + id;
      link.textContent = name;
      const amount = document.createElement("span");
      amount.textContent = quantity + " × " + currency.format(itemPrice);
      const controls = document.createElement("div");
      for (const [label, accessibleLabel, change] of [["−", "Giảm số lượng", -1], ["+", "Tăng số lượng", 1], ["Xóa", "Xóa", -quantity]]) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = label;
        button.setAttribute("aria-label", accessibleLabel + " " + name);
        button.addEventListener("click", () => {
          if (!update(key, change)) {
            status.textContent = "Trình duyệt không lưu được giỏ hàng.";
            return;
          }
          status.textContent = "Đã cập nhật giỏ hàng.";
          render();
          const nextControl = [...list.querySelectorAll("button")].find((item) => item.getAttribute("aria-label") === accessibleLabel + " " + name);
          (nextControl ?? document.querySelector("[data-continue-shopping]")).focus();
        });
        controls.append(button);
      }
      row.append(image, link, amount, controls);
      list.append(row);
    }
    if (!list.children.length) {
      const empty = document.createElement("li");
      empty.textContent = "Giỏ hàng đang trống.";
      list.append(empty);
    }
    total.textContent = currency.format(subtotal);
  }
  render();
})();
