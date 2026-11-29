from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Max, Min
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import FREE_DELIVERY_FROM, Cart
from .forms import CheckoutForm, LoginForm, RegisterForm
from .models import Order, OrderItem, Product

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


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("home")
    else:
        form = LoginForm(request)

    return render(request, "shop/login.html", {"form": form, "next": next_url})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Аккаунт создан")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "shop/register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("home")


def about(request):
    return render(request, "shop/about.html", {"active_nav": "about"})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = (
        Product.objects.filter(pet=product.pet)
        .exclude(pk=product.pk)
        .order_by("featured_order", "id")[:3]
    )
    return render(
        request,
        "shop/product.html",
        {"product": product, "related": related, "active_nav": "catalog"},
    )


@login_required
def account(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "shop/account.html", {"orders": orders})


@login_required
def account_order(request, token):
    order = get_object_or_404(Order, token=token, user=request.user)
    return render(request, "shop/account_order.html", {"order": order})


@require_POST
@login_required
def reorder(request, token):
    order = get_object_or_404(Order, token=token, user=request.user)
    cart = Cart(request)
    added = 0
    for item in order.items.select_related("product"):
        if item.product:
            cart.add(item.product, item.quantity)
            added += 1
    if added:
        messages.success(request, "Товары из заказа снова в корзине")
    else:
        messages.error(request, "Товаров из этого заказа больше нет в каталоге")
    return redirect("cart")


@require_POST
@login_required
def cancel_order(request, token):
    order = get_object_or_404(Order, token=token, user=request.user)
    if order.status in (Order.STATUS_NEW, Order.STATUS_PROCESSING):
        order.status = Order.STATUS_CANCELED
        order.save(update_fields=["status", "updated_at"])
        messages.success(request, "Заказ отменён")
    else:
        messages.error(request, "Этот заказ уже нельзя отменить")
    return redirect("account_order", token=order.token)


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
    cart = Cart(request)
    if cart.is_empty():
        messages.info(request, "Корзина пуста — сначала добавьте корм.")
        return redirect("cart")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                order.promo_code = cart.promo
                order.subtotal = cart.subtotal
                order.discount = cart.discount
                order.delivery_cost = (
                    0 if cart.subtotal >= FREE_DELIVERY_FROM else order.delivery_price
                )
                order.total = order.subtotal - order.discount + order.delivery_cost
                order.save()

                for item in cart:
                    product = item["product"]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        name=product.name,
                        subtitle=product.subtitle,
                        price=product.price,
                        quantity=item["quantity"],
                    )

            cart.clear()
            return redirect("checkout_success", token=order.token)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "name": request.user.first_name or request.user.username,
                "email": request.user.email,
            }
        form = CheckoutForm(initial=initial)

    return render(
        request,
        "shop/checkout.html",
        {"form": form, "cart": cart, "delivery_prices": Order.DELIVERY_PRICES},
    )


def checkout_success(request, token):
    order = get_object_or_404(Order, token=token)
    return render(request, "shop/checkout_success.html", {"order": order})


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

