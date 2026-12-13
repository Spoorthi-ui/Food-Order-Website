import json
from pathlib import Path

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from shop.models import Category, Food


class Command(BaseCommand):
    help = "Load your food list (shop/data/foods.json) and create demo logins"

    def handle(self, *args, **options):
        data = json.loads((Path(__file__).resolve().parents[2] / "data" / "foods.json")
                          .read_text(encoding="utf-8"))
        for f in data:
            cat, _ = Category.objects.get_or_create(name=f["category"])
            Food.objects.update_or_create(
                id=f["id"],
                defaults={"name": f["name"], "price": f["price"],
                          "category": cat, "image_url": f["image"]})
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
        if not User.objects.filter(username="demo").exists():
            User.objects.create_user("demo", password="demo123")
        self.stdout.write(self.style.SUCCESS(
            f"Loaded {len(data)} food items. Admin: admin / admin123   Customer: demo / demo123"))
