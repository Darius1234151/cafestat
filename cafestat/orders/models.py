from django.db import models
from .constants import CATEGORY_CHOICES, STATUS_CHOICES, PAYMENT_CHOICES

class Order(models.Model):
    order_number = models.CharField("Тапсырыс нөмірі", max_length=50, unique=True)
    item_name = models.CharField("Тағам/Сусын атауы", max_length=100)
    category = models.CharField("Категория", max_length=20, choices=CATEGORY_CHOICES)
    quantity = models.IntegerField("Саны", default=1)
    price = models.DecimalField("Бағасы (₸)", max_digits=10, decimal_places=2)
    total_amount = models.DecimalField("Жалпы сомасы (₸)", max_digits=10, decimal_places=2)
    status = models.CharField("Мәртебесі", max_length=20, choices=STATUS_CHOICES, default='COMPLETED')
    payment_method = models.CharField("Төлем түрі", max_length=20, choices=PAYMENT_CHOICES, default='QR')
    created_at = models.DateTimeField("Уақыты")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Тапсырыс"
        verbose_name_plural = "Тапсырыстар"

    def __str__(self):
        return f"№{self.order_number} - {self.item_name}"