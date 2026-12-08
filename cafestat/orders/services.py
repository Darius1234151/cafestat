import pandas as pd
from django.conf import settings
from .models import Order

FIELDS = [
    "id", "order_number", "item_name", "category", "quantity",
    "price", "total_amount", "status", "payment_method", "created_at"
]

def get_events_dataframe(queryset=None):
    """QuerySet-ті DataFrame-ге айналдырады (уақыты жергілікті белдеуге ауысады)."""
    qs = Order.objects.all() if queryset is None else queryset
    df = pd.DataFrame(list(qs.values(*FIELDS)), columns=FIELDS)
    if not df.empty:
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert(
            settings.TIME_ZONE
        )
    return df

def import_events_df(df):
    """cleaning.clean_events_df() қайтарған таза DataFrame-ді базаға сақтайды."""
    events = [
        Order(
            order_number=row.order_number,
            item_name=row.item_name,
            category=row.category,
            quantity=int(row.quantity),
            price=row.price,
            total_amount=row.total_amount,
            status=row.status,
            payment_method=row.payment_method,
            created_at=row.created_at.to_pydatetime(),
        )
        for row in df.itertuples(index=False)
    ]
    Order.objects.bulk_create(events, batch_size=500, ignore_conflicts=True)
    return len(events)
