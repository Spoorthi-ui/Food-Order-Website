from django.contrib.auth.models import User
from django.test import TestCase

from .models import Category, Food, Order


class ShopTests(TestCase):
    def setUp(self):
        pizza = Category.objects.create(name="Pizza")
        drinks = Category.objects.create(name="Drinks")
        self.p = Food.objects.create(category=pizza, name="Cheese Pizza", price=99)
        self.d = Food.objects.create(category=drinks, name="Mojito", price=100)
        self.off = Food.objects.create(category=drinks, name="Gone", price=10, available=False)
        self.user = User.objects.create_user("alice", password="secret12")

    def test_public_pages_load_without_login(self):
        for url in ["/login/", "/register/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_site_pages_redirect_to_login_when_logged_out(self):
        for url in ["/", "/food/", "/cart/", "/orders/"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertIn("/login/", r["Location"], url)

    def test_site_pages_load_after_login(self):
        self.client.login(username="alice", password="secret12")
        for url in ["/", "/food/", "/cart/", "/orders/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_nav_hides_site_links_when_logged_out(self):
        html = self.client.get("/login/").content.decode()
        self.assertNotIn('href="/food/"', html)
        self.assertIn('href="/register/"', html)

    def login(self):
        self.client.login(username="alice", password="secret12")

    def add(self, food, times=1):
        for _ in range(times):
            self.client.post("/cart/add/", {"food_id": food.id})

    def test_food_page_filters_and_hides_unavailable(self):
        self.login()
        html = self.client.get("/food/").content.decode()
        self.assertIn("Cheese Pizza", html)
        self.assertIn("Mojito", html)
        self.assertNotIn("Gone", html)
        html = self.client.get("/food/?category=Pizza").content.decode()
        self.assertIn("Cheese Pizza", html)
        self.assertNotIn("Mojito", html)
        html = self.client.get("/food/?q=moji").content.decode()
        self.assertIn("Mojito", html)
        self.assertNotIn("Cheese Pizza", html)

    def test_no_javascript_anywhere(self):
        self.login()
        for url in ["/", "/food/", "/cart/", "/orders/", "/login/"]:
            self.assertNotIn("<script", self.client.get(url).content.decode().lower(), url)

    def test_cart_needs_login(self):
        r = self.client.post("/cart/add/", {"food_id": self.p.id})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login/", r["Location"])

    def test_add_and_remove_cart(self):
        self.login()
        self.add(self.p, 2)
        self.add(self.d)
        html = self.client.get("/cart/").content.decode()
        self.assertIn("Total Price: ₹298/-", html)
        self.client.post("/cart/remove/", {"food_id": self.p.id})
        self.assertIn("Total Price: ₹100/-", self.client.get("/cart/").content.decode())

    def test_cannot_add_unavailable_food(self):
        self.login()
        r = self.client.post("/cart/add/", {"food_id": self.off.id})
        self.assertEqual(r.status_code, 404)

    def test_clear_cart(self):
        self.login()
        self.add(self.p)
        r = self.client.post("/cart/clear/")
        self.assertRedirects(r, "/")
        self.assertIn("Total Price: ₹0/-", self.client.get("/cart/").content.decode())

    def test_checkout_saves_order_with_server_prices(self):
        self.login()
        self.add(self.p, 2)
        self.add(self.d)
        r = self.client.post("/cart/checkout/")
        self.assertRedirects(r, "/orders/")
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.total, 298)
        # cart is emptied after checkout
        self.assertIn("Total Price: ₹0/-", self.client.get("/cart/").content.decode())

    def test_empty_checkout_rejected(self):
        self.login()
        self.client.post("/cart/checkout/")
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_needs_login(self):
        r = self.client.post("/cart/checkout/")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Order.objects.count(), 0)

    def test_add_redirect_ignores_external_next(self):
        self.login()
        r = self.client.post("/cart/add/", {"food_id": self.p.id, "next": "https://evil.example/"})
        self.assertRedirects(r, "/food/")

    def test_user_sees_only_own_orders(self):
        other = User.objects.create_user("bob", password="secret12")
        o = Order.objects.create(user=other)
        o.items.create(food=self.p, quantity=1, price=99)
        self.client.login(username="alice", password="secret12")
        self.assertNotContains(self.client.get("/orders/"), "Order #%d" % o.id)

    def test_register_then_login_flow(self):
        r = self.client.post("/register/", {"username": "newuser", "password1": "Strong#Pass12",
                                            "password2": "Strong#Pass12"})
        self.assertRedirects(r, "/login/")
        # registering does NOT log the user in
        self.assertEqual(self.client.get("/").status_code, 302)
        r = self.client.post("/login/", {"username": "newuser", "password": "Strong#Pass12"})
        self.assertRedirects(r, "/")
        self.assertEqual(self.client.get("/food/").status_code, 200)

    def test_wrong_password_stays_on_login(self):
        r = self.client.post("/login/", {"username": "alice", "password": "nope"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_seed_loads_all_54_foods(self):
        from django.core.management import call_command
        call_command("seed", verbosity=0)
        self.assertGreaterEqual(Food.objects.filter(id__lte=54).count(), 54)
        self.assertTrue(User.objects.filter(username="admin", is_superuser=True).exists())
