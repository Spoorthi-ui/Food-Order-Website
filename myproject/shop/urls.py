from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("food/", views.food_page, name="food"),
    path("cart/", views.cart_page, name="cart"),
    path("orders/", views.orders_page, name="orders"),
    path("login/", auth_views.LoginView.as_view(template_name="shop/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("cart/add/", views.add_to_cart, name="cart-add"),
    path("cart/remove/", views.remove_from_cart, name="cart-remove"),
    path("cart/clear/", views.clear_cart, name="cart-clear"),
    path("cart/checkout/", views.checkout, name="checkout"),
]
