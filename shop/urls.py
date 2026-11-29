from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("about/", views.about, name="about"),
    path("catalog/", views.catalog, name="catalog"),
    path("product/<slug:slug>/", views.product_detail, name="product"),
    path("account/", views.account, name="account"),
    path("account/orders/<uuid:token>/", views.account_order, name="account_order"),
    path("account/orders/<uuid:token>/reorder/", views.reorder, name="reorder"),
    path("account/orders/<uuid:token>/cancel/", views.cancel_order, name="cancel_order"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:product_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("cart/promo/", views.cart_promo, name="cart_promo"),
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/<uuid:token>/", views.checkout_success, name="checkout_success"),
]
