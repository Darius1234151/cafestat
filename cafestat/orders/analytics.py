"""Pandas арқылы тапсырыстарды талдау (Django-ға тәуелсіз)."""
import pandas as pd
from .constants import CATEGORY_CHOICES, STATUS_CHOICES, PAYMENT_CHOICES

CATEGORY_LABELS = dict(CATEGORY_CHOICES) if isinstance(CATEGORY_CHOICES, (list, tuple)) else CATEGORY_CHOICES
STATUS_LABELS = dict(STATUS_CHOICES) if isinstance(STATUS_CHOICES, (list, tuple)) else STATUS_CHOICES
PAYMENT_LABELS = dict(PAYMENT_CHOICES) if isinstance(PAYMENT_CHOICES, (list, tuple)) else PAYMENT_CHOICES


def summary(df):
    """Басты көрсеткіштер (KPI)."""
    if df.empty:
        return {"total_orders": 0, "total_revenue": 0, "avg_check": 0, "cancelled": 0}

    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0)
    return {
        "total_orders": int(len(df)),
        "total_revenue": round(float(df["total_amount"].sum()), 2),
        "avg_check": round(float(df["total_amount"].mean()), 2),
        "cancelled": int((df["status"] == "CANCELLED").sum()),
    }


def _count_by(df, column, labels):
    """Баған бойынша топтап санау."""
    if df.empty:
        return pd.DataFrame(columns=[column, "label", "count", "share"])

    counts = df.groupby(column).size().reindex(list(labels.keys()), fill_value=0)
    out = counts.rename("count").rename_axis(column).reset_index()
    out["label"] = out[column].map(labels).fillna(out[column])
    total = int(out["count"].sum())
    out["share"] = (out["count"] / total * 100).round(1) if total else 0.0
    return out[[column, "label", "count", "share"]]


def by_category(df):
    """Категориялар бойынша тапсырыс саны."""
    out = _count_by(df, "category", CATEGORY_LABELS)
    return out.sort_values("count", ascending=False).reset_index(drop=True)


def by_status(df):
    """Мәртебелер бойынша тапсырыс саны."""
    return _count_by(df, "status", STATUS_LABELS)


def by_payment(df):
    """Төлем түрі бойынша тапсырыстар."""
    return _count_by(df, "payment_method", PAYMENT_LABELS)


def per_day(df):
    """Күн сайынғы тапсырыстар динамикасы."""
    if df.empty:
        return pd.DataFrame({"date": [], "count": [], "revenue": []})

    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0)
    work = df.copy()
    work["date"] = work["created_at"].dt.date

    grouped = work.groupby("date").agg(
        count=("id", "size"),
        revenue=("total_amount", "sum")
    ).reset_index()

    full_dates = pd.date_range(grouped["date"].min(), grouped["date"].max(), freq="D").date
    grouped = grouped.set_index("date").reindex(full_dates, fill_value=0).reset_index()
    grouped.rename(columns={"index": "date"}, inplace=True)
    return grouped


def top_items(df, n=10):
    """Ең көп сатылған тағамдар/сусындар."""
    if df.empty:
        return pd.DataFrame(columns=["item_name", "total_qty", "total_sum"])

    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(0)

    out = (
        df.groupby("item_name")
        .agg(
            total_qty=("quantity", "sum"),
            total_sum=("total_amount", "sum")
        )
        .reset_index()
        .sort_values("total_qty", ascending=False)
        .head(n)
        .reset_index(drop=True)
    )
    return out


def to_table(df, headers=None):
    """DataFrame-ді HTML кестесіне айналдыру."""
    if headers:
        df = df[list(headers.keys())].rename(columns=headers)
    return df.to_html(classes="table", index=False, border=0, na_rep="—")