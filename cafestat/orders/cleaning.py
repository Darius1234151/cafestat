import pandas as pd
from .constants import CATEGORY_CHOICES, STATUS_CHOICES, PAYMENT_CHOICES

REQUIRED_COLUMNS = [
    "order_number", "item_name", "category", "quantity",
    "price", "total_amount", "status", "payment_method", "created_at"
]
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"  # Мысалы: 2026-10-05 14:30:00

# Тексеруге арналған жарамды мәндер тізімі
VALID_CATEGORIES = [c[0] for c in CATEGORY_CHOICES] if isinstance(CATEGORY_CHOICES, (list, tuple)) else list(
    CATEGORY_CHOICES.keys())
VALID_STATUSES = [s[0] for s in STATUS_CHOICES] if isinstance(STATUS_CHOICES, (list, tuple)) else list(
    STATUS_CHOICES.keys())
VALID_PAYMENTS = [p[0] for p in PAYMENT_CHOICES] if isinstance(PAYMENT_CHOICES, (list, tuple)) else list(
    PAYMENT_CHOICES.keys())


def clean_orders_df(raw, tz="Asia/Almaty"):
    """Шикі DataFrame-ді тексеріп, жарамды жолдарды қайтарады.

    Қайтарады: (таза DataFrame, есеп dict).
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError("CSV файлында міндетті бағандар жоқ: " + ", ".join(missing))

    df = raw.copy()[REQUIRED_COLUMNS]

    # 1. Мәндерді мәтінге айналдырып, артық бос орындарды тазалау
    for col in REQUIRED_COLUMNS:
        df[col] = df[col].fillna("").astype(str).str.strip()

    report = {"total": len(df)}

    # 2. Уақытты тексеру (қате формат NaT-қа айналады)
    ts = pd.to_datetime(df["created_at"], format=TIME_FORMAT, errors="coerce")
    ts = ts.dt.tz_localize(tz, ambiguous="NaT", nonexistent="NaT")
    bad_time = ts.isna()
    report["invalid_timestamp"] = int(bad_time.sum())
    df = df.assign(created_at=ts)[~bad_time].copy()

    # 3. Сандық өрістерді тексеру (саны, бағасы, жалпы сомасы)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")

    bad_num = df["quantity"].isna() | df["price"].isna() | df["total_amount"].isna()
    report["invalid_numbers"] = int(bad_num.sum())
    df = df[~bad_num].copy()

    # 4. Регистрді біріздендіру және таңдау өрістерін тексеру
    df["category"] = df["category"].str.upper()
    df["status"] = df["status"].str.upper()
    df["payment_method"] = df["payment_method"].str.upper()

    ok_cat = df["category"].isin(VALID_CATEGORIES)
    ok_stat = df["status"].isin(VALID_STATUSES)
    ok_pay = df["payment_method"].isin(VALID_PAYMENTS)

    report["invalid_category"] = int((~ok_cat).sum())
    report["invalid_status"] = int((~ok_stat).sum())
    report["invalid_payment"] = int((~ok_pay).sum())

    df = df[ok_cat & ok_stat & ok_pay].copy()

    # 5. Қайталанатын тапсырыс нөмірлерін алып тастау
    before = len(df)
    df = df.drop_duplicates(subset=["order_number"])
    report["duplicates"] = before - len(df)

    df = df.reset_index(drop=True)
    report["valid"] = len(df)
    report["skipped"] = report["total"] - report["valid"]
    return df, report