from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Max, Min
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart
from .models import Product

SORT_OPTIONS = [
    ("popular", "По популярности"),
    ("price_asc", "Сначала дешевле"),
    ("price_desc", "Сначала дороже"),
    ("new", "Сначала новинки"),
]

PAGE_SIZE = 6


def home(request):
    featured = Product.objects.filter(featured_order__gt=0).order_by("featured_order")[:3]
    return render(request, "shop/home.html", {"featured": featured})


def catalog(request):
    products = Product.objects.all()

    query = request.GET.get("q", "").strip()
    if query:
        needle = query.casefold()
        matching_ids = [
            product.id
            for product in Product.objects.all()
            if needle in product.name.casefold()
            or needle in product.subtitle.casefold()
            or needle in product.flavor.casefold()
        ]
        products = products.filter(id__in=matching_ids)

    valid_pets = dict(Product.PET_CHOICES)
    valid_ages = dict(Product.AGE_CHOICES)
    valid_ingredients = dict(Product.INGREDIENT_CHOICES)

    pets = [value for value in request.GET.getlist("pet") if value in valid_pets]
    ages = [value for value in request.GET.getlist("age") if value in valid_ages]
    ingredients = [
        value for value in request.GET.getlist("ingredient") if value in valid_ingredients
    ]

    if pets:
        products = products.filter(pet__in=pets)
    if ages:
        products = products.filter(age__in=ages)
    if ingredients:
        products = products.filter(ingredient__in=ingredients)

    bounds = Product.objects.aggregate(min_price=Min("price"), max_price=Max("price"))
    min_price = bounds["min_price"] or 0
    max_price = bounds["max_price"] or 0

    def as_int(name):
        try:
            return int(request.GET.get(name, ""))
        except (TypeError, ValueError):
            return None

    price_min = as_int("price_min")
    price_max = as_int("price_max")
    if price_min is not None:
        products = products.filter(price__gte=price_min)
    if price_max is not None:
        products = products.filter(price__lte=price_max)

    sort = request.GET.get("sort", "popular")
    orderings = {
        "popular": ["-popularity", "-id"],
        "price_asc": ["price", "id"],
        "price_desc": ["-price", "id"],
        "new": ["-created_at", "-id"],
    }
    products = products.order_by(*orderings.get(sort, orderings["popular"]))

    pet_counts = {
        value: Product.objects.filter(pet=value).count() for value in valid_pets
    }

    paginator = Paginator(products, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "active_nav": "catalog",
        "page_obj": page_obj,
        "total_count": paginator.count,
        "query": query,
        "pets": pets,
        "ages": ages,
        "ingredients": ingredients,
        "price_min": price_min,
        "price_max": price_max,
        "min_price": min_price,
        "max_price": max_price,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
        "pet_options": [
            (value, label, pet_counts[value]) for value, label in Product.PET_CHOICES
        ],
        "age_options": Product.AGE_CHOICES,
        "ingredient_options": Product.INGREDIENT_CHOICES,
    }
    return render(request, "shop/catalog.html", context)


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except (TypeError, ValueError):
        quantity = 1
    cart.add(product, quantity)
    messages.success(request, f"«{product.name}» — в корзине")

    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("home")


def cart_detail(request):
    return render(request, "shop/cart.html")


def checkout(request):
    return render(request, "shop/checkout.html")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.success(request, f"«{product.name}» удалён из корзины")
    return redirect(reverse("cart") + "#cart-items")


@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    cart.set_quantity(product, max(1, quantity))
    return redirect(reverse("cart") + f"#item-{product.id}")


@require_POST
def cart_promo(request):
    cart = Cart(request)
    code = request.POST.get("promo", "").strip()
    if not code:
        cart.clear_promo()
        messages.info(request, "Промокод убран")
    elif cart.apply_promo(code):
        messages.success(request, f"Промокод {code.upper()} применён")
    else:
        messages.error(request, "Такой промокод не найден")
    return redirect(reverse("cart") + "#order")

