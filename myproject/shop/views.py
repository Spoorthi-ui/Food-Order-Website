from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Category, Food, Order, OrderItem


@login_required
def home(request):
    return render(request, "shop/index.html", {"categories": Category.objects.all()})


@login_required
def food_page(request):
    """Food list. Category and search are plain GET form fields (?category=Pizza&q=cheese)."""
    selected = request.GET.get("category", "All")
    text = request.GET.get("q", "").strip()

    foods = Food.objects.filter(available=True).select_related("category")
    if selected != "All":
        foods = foods.filter(category__name=selected)
    if text:
        foods = foods.filter(name__icontains=text)

    return render(request, "shop/food.html", {
        "categories": Category.objects.all(),
        "foods": foods,
        "selected": selected,
        "q": text,
    })


# ---------- Cart (kept in the Django session: {food_id: quantity}) ----------

def _get_cart(request):
    return request.session.get("cart", {})


def _save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def _safe_next(request, fallback):
    nxt = request.POST.get("next", "")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return nxt
    return fallback


@login_required
def cart_page(request):
    cart = _get_cart(request)
    foods = Food.objects.filter(id__in=[int(i) for i in cart]).select_related("category")
    lines, total = [], 0
    for f in foods:
        qty = cart[str(f.id)]
        lines.append({"food": f, "quantity": qty, "subtotal": f.price * qty})
        total += f.price * qty
    return render(request, "shop/cart.html", {"lines": lines, "total": total})


@login_required
@require_POST
def add_to_cart(request):
    food = get_object_or_404(Food, id=request.POST.get("food_id"), available=True)
    cart = _get_cart(request)
    key = str(food.id)
    cart[key] = min(cart.get(key, 0) + 1, 50)
    _save_cart(request, cart)
    messages.success(request, f"{food.name} added to cart")
    return redirect(_safe_next(request, "food"))


@login_required
@require_POST
def remove_from_cart(request):
    cart = _get_cart(request)
    cart.pop(str(request.POST.get("food_id", "")), None)
    _save_cart(request, cart)
    return redirect("cart")


@login_required
@require_POST
def clear_cart(request):
    _save_cart(request, {})
    return redirect("home")


@login_required
@require_POST
def checkout(request):
    """Create an order from the cart. Prices always come from the database."""
    cart = _get_cart(request)
    if not cart:
        messages.error(request, "Your cart is empty")
        return redirect("cart")

    foods = Food.objects.in_bulk([int(i) for i in cart])
    if len(foods) != len(cart) or not all(f.available for f in foods.values()):
        messages.error(request, "Some items are no longer available. Please review your cart.")
        return redirect("cart")

    with transaction.atomic():
        order = Order.objects.create(user=request.user)
        for food_id, food in foods.items():
            OrderItem.objects.create(order=order, food=food,
                                     quantity=cart[str(food_id)], price=food.price)

    _save_cart(request, {})
    messages.success(request, "Thank you for ordering with us. Order again!")
    return redirect("orders")




@login_required
def orders_page(request):
    orders = (Order.objects.filter(user=request.user)
              .prefetch_related("items__food"))
    return render(request, "shop/orders.html", {"orders": orders})


def register(request):
    """Create the account only. The user must then login to enter the site."""
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created successfully. Please login to continue.")
        return redirect("login")
    return render(request, "shop/register.html", {"form": form})
