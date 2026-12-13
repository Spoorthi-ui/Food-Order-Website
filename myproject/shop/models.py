from django.contrib.auth.models import User
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Food(models.Model):
    category = models.ForeignKey(Category, related_name="foods", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField(help_text="Price in rupees")
    image_url = models.URLField(max_length=500, blank=True)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Order(models.Model):
    PLACED, PREPARING, DELIVERED = "PLACED", "PREPARING", "DELIVERED"
    STATUS_CHOICES = [(PLACED, "Placed"), (PREPARING, "Preparing"), (DELIVERED, "Delivered")]

    user = models.ForeignKey(User, related_name="orders", on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PLACED)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    @property
    def total(self):
        return sum(i.price * i.quantity for i in self.items.all())

    def __str__(self):
        return f"Order #{self.pk} - {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    food = models.ForeignKey(Food, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    # Copied at order time, so old orders keep the price they were bought at.
    price = models.PositiveIntegerField()

    @property
    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.food.name}"
