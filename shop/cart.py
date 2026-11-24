from decimal import Decimal

from .models import Product

CART_SESSION_KEY = "cart"
PROMO_SESSION_KEY = "promo"
FREE_DELIVERY_FROM = 3000
DELIVERY_COST = 290
PROMO_CODES = {"ПРИВЕТ": 15}


class Cart:
    def __init__(self, request):
        self.request = request
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if not isinstance(cart, dict):
            cart = {}
            self.session[CART_SESSION_KEY] = cart
        self.cart = cart

    def save(self):
        self.session[CART_SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1):
        product_id = str(product.id)
        item = self.cart.get(product_id, 0)
        if isinstance(item, dict):
            item = item.get("quantity", 0)
        self.cart[product_id] = int(item) + int(quantity)
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def set_quantity(self, product, quantity):
        quantity = int(quantity)
        if quantity <= 0:
            self.remove(product)
            return
        self.cart[str(product.id)] = quantity
        self.save()

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.session.pop(PROMO_SESSION_KEY, None)
        self.session.modified = True
        self.cart = {}

    @property
    def promo(self):
        return self.session.get(PROMO_SESSION_KEY, "")

    def apply_promo(self, code):
        code = (code or "").strip().upper().replace("Ё", "Е")
        if code in PROMO_CODES:
            self.session[PROMO_SESSION_KEY] = code
            self.session.modified = True
            return True
        return False

    def clear_promo(self):
        self.session.pop(PROMO_SESSION_KEY, None)
        self.session.modified = True

    def __iter__(self):
        products = Product.objects.filter(id__in=self.cart.keys())
        products = {str(p.id): p for p in products}
        for product_id, quantity in list(self.cart.items()):
            product = products.get(str(product_id))
            if not product:
                del self.cart[str(product_id)]
                self.save()
                continue
            if isinstance(quantity, dict):
                quantity = quantity.get("quantity", 1)
                self.cart[str(product_id)] = quantity
            quantity = int(quantity)
            yield {
                "product": product,
                "quantity": quantity,
                "line_total": product.price * quantity,
                "line_old_total": (product.old_price or product.price) * quantity,
            }

    def __len__(self):
        return sum(int((v.get("quantity", 1) if isinstance(v, dict) else v)) for v in self.cart.values())

    @property
    def total_quantity(self):
        return len(self)

    def is_empty(self):
        return len(self) == 0

    @property
    def subtotal(self):
        return sum(item["line_total"] for item in self)

    @property
    def old_subtotal(self):
        return sum(item["line_old_total"] for item in self)

    @property
    def savings(self):
        return self.old_subtotal - self.subtotal

    @property
    def promo_percent(self):
        return PROMO_CODES.get(self.promo, 0)

    @property
    def discount(self):
        if not self.promo_percent:
            return 0
        return int(Decimal(self.subtotal) * Decimal(self.promo_percent) / Decimal(100))

    @property
    def delivery(self):
        if self.is_empty():
            return 0
        if self.subtotal >= FREE_DELIVERY_FROM:
            return 0
        return DELIVERY_COST

    @property
    def total(self):
        return self.subtotal - self.discount + self.delivery

    @property
    def until_free_delivery(self):
        return max(0, FREE_DELIVERY_FROM - self.subtotal)
