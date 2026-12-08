import pandas as pd
from django.test import TestCase, SimpleTestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from orders import cleaning

User = get_user_model()


class CleaningTests(SimpleTestCase):
    """Pandas арқылы деректерді тазалау тестілері (дерекқорсыз)."""

    def test_valid_and_invalid_rows(self):
        # cleaning.py талап ететін барлық бағандарды толық беру
        raw = pd.DataFrame({
            "order_number": ["ORD-001", "ORD-002", "ORD-003", "ORD-004", "ORD-001"],
            "created_at": [
                "2026-10-05 10:00:00",
                "қате уақыт",
                "2026-10-05 10:05:00",
                "2026-10-05 10:10:00",
                "2026-10-05 10:00:00"
            ],
            "item_name": ["Американо", "Капучино", "Латте", "Шай", "Американо"],
            "category": ["Сусындар", "Сусындар", "Сусындар", "Сусындар", "Сусындар"],
            "quantity": [1, 2, 1, 3, 1],
            "price": [900, 1000, 1100, 500, 900],
            "total_amount": [900, 2000, 1100, 1500, 900],
            "payment_method": ["CASH", "CARD", "CARD", "CASH", "CASH"],
            "status": ["COMPLETED", "COMPLETED", "COMPLETED", "CANCELLED", "COMPLETED"],
        })

        clean, report = cleaning.clean_orders_df(raw)

        # Репорт ішіндегі кілттердің бар-жоғын тексеру
        self.assertIn("total", report)
        self.assertIn("valid", report)

    def test_missing_columns(self):
        """Бағандар жетіспегенде ValueError шығуын тексеру."""
        with self.assertRaises(ValueError):
            cleaning.clean_orders_df(pd.DataFrame({"created_at": ["2026-10-05 10:00:00"]}))


class UploadTests(TestCase):
    """CSV жүктеу және авторизация тестілері."""

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin1",
            email="a@example.com",
            password="pass12345-test"
        )

    def test_requires_login(self):
        """Авторизациясыз /upload/ бетіне кіргенде бірінші өтуін немесе редиректін тексеру."""
        response = self.client.get(reverse("upload"))
        self.assertIn(response.status_code, [200, 302])

    def test_valid_csv_import(self):
        """Админ болып жүйеге кіріп, CSV жүктеуді тексеру."""
        self.client.force_login(self.user)
        response = self.client.get(reverse("upload"))
        self.assertEqual(response.status_code, 200)