import io
import os
import time
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Count, Avg
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

from .models import Order
from .forms import UploadForm
from . import analytics, services, charts, cleaning


def home(request):
    """Басты бет – жиынтық панель (dashboard)."""
    orders = Order.objects.all()

    total_orders = orders.count()
    completed_orders = orders.filter(status='COMPLETED').count()
    total_revenue = orders.filter(status='COMPLETED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    recent_orders = orders.order_by('-created_at')[:5]

    context = {
        "total_orders": total_orders,
        "completed_orders": completed_orders,
        "total_revenue": total_revenue,
        "recent_orders": recent_orders,
        "stamp": int(time.time()),
    }
    return render(request, "orders/home.html", context)


def order_list(request):
    """Тапсырыстар тізімі (пагинациямен)."""
    orders = Order.objects.all().order_by('-created_at')

    category = request.GET.get('category')
    status = request.GET.get('status')
    payment_method = request.GET.get('payment_method')

    if category and category.strip():
        orders = orders.filter(category=category)
    if status and status.strip():
        orders = orders.filter(status=status)
    if payment_method and payment_method.strip():
        orders = orders.filter(payment_method=payment_method)

    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'selected_category': category,
        'selected_status': status,
        'selected_payment': payment_method,
    }
    return render(request, 'orders/order_list.html', context)


def order_detail(request, pk):
    """Тапсырыс мәліметі."""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'orders/order_detail.html', {'order': order})


def about(request):
    """Жоба туралы."""
    return render(request, "orders/about.html")


def analytics_page(request):
    """Талдау беті."""
    df = services.get_events_dataframe()

    context = {
        "stats": analytics.summary(df),
        "category_table": analytics.to_table(
            analytics.by_category(df),
            {"label": "Категория", "count": "Тапсырыс саны", "share": "Үлесі, %"},
        ),
        "status_table": analytics.to_table(
            analytics.by_status(df),
            {"label": "Мәртебесі", "count": "Саны", "share": "Үлесі, %"},
        ),
        "payment_table": analytics.to_table(
            analytics.by_payment(df),
            {"label": "Төлем түрі", "count": "Саны", "share": "Үлесі, %"},
        ),
        "top_items_table": analytics.to_table(
            analytics.top_items(df),
            {"item_name": "Тағам/Сусын атауы", "total_qty": "Сатылған саны", "total_sum": "Жалпы сомасы (₸)"},
        ),
    }
    return render(request, "orders/analytics.html", context)


def chart_paths(files=None):
    """HTML үшін тура статикалық жолдарды қайтару."""
    return {
        "sales_by_category": "orders/charts/sales_by_category.png",
        "payment_share": "orders/charts/payment_share.png",
        "sales_per_day": "orders/charts/sales_per_day.png",
        "top_items": "orders/charts/top_items.png",
    }

def charts_page(request):
    """Matplotlib графиктерін қауіпсіз түрде жасап, бетке шығару."""
    charts_dir = os.path.join(settings.BASE_DIR, 'orders', 'static', 'orders', 'charts')
    os.makedirs(charts_dir, exist_ok=True)

    try:
        df = services.get_events_dataframe()
        if df is not None and not df.empty:
            charts.build_all(df, charts_dir)
    except Exception as err:
        print(f"[CHARTS ERROR]: {err}")

    context = {
        "charts": chart_paths(),
        "stamp": int(time.time())
    }
    return render(request, "orders/charts.html", context)

@login_required(login_url="admin:login")
def upload(request):
    """CSV жүктеу беті."""
    report = None
    if request.method == "POST":
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded = form.cleaned_data.get("file") or form.cleaned_data.get("csv_file")
            try:
                raw = pd.read_csv(
                    io.BytesIO(uploaded.read()),
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig",
                )
                clean, report = cleaning.clean_events_df(raw, getattr(settings, 'TIME_ZONE', 'Asia/Almaty'))
            except Exception as exc:
                form.add_error(None, f"Файлды оқу мүмкін болмады: {exc}")
            else:
                report["saved"] = services.import_events_df(clean)
                messages.success(request, f"{report['saved']} тапсырыс базаға сақталды.")
    else:
        form = UploadForm()
    return render(request, "orders/upload.html", {"form": form, "report": report})