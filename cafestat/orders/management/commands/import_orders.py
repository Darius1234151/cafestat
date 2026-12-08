import csv
from datetime import datetime
from django.core.management.base import BaseCommand
from django.utils.timezone import make_aware
from orders.models import Order

class Command(BaseCommand):
    help = 'CSV файлынан тапсырыстарды дерекқорға жүктейді'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Бұрынғы деректерді тазалау')

    def handle(self, *args, **options):
        if options['clear']:
            Order.objects.all().delete()
            self.stdout.write(self.style.WARNING("Бұрынғы енгізілген тапсырыстар тазаланды."))

        file_path = 'data/orders.csv'
        count = 0
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                created_at_dt = datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S')
                Order.objects.create(
                    order_number=row['order_number'],
                    item_name=row['item_name'],
                    category=row['category'],
                    quantity=int(row['quantity']),
                    price=float(row['price']),
                    total_amount=float(row['total_amount']),
                    status=row['status'],
                    payment_method=row['payment_method'],
                    created_at=make_aware(created_at_dt)
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Сәтті орындалды: {count} тапсырыс жүктелді."))