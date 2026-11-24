from .cart import Cart


def cart(request):
    current_cart = Cart(request)
    return {
        "cart": current_cart,
        "cart_count": len(current_cart),
    }
