import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def load_raw(path="data/orders.csv"):
    """Read raw orders CSV with every value as text."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


# AI-assisted (Gemini), checked by me
def clean_orders(raw):
    """Return a cleaned copy of raw orders applying rules R1 through R8 in order."""
    df = raw.copy()
    orig_cols = list(df.columns)

    # R1: Strip leading and trailing spaces from every value
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    # R2: Title case for category, UPPER case for payment
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3: Convert unit_price ("Rs 1,250" -> 1250) into an integer
    cleaned_price = (
        df["unit_price"]
        .str.replace("Rs", "", case=False, regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df["unit_price"] = pd.to_numeric(cleaned_price).astype(int)

    # R4: Parse mixed YYYY-MM-DD and DD-MM-YYYY dates into pandas datetime
    dt_iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    dt_dmy = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")
    df["order_date"] = dt_iso.fillna(dt_dmy)

    # R5: Map delivered_late and returned ("Yes"/"No" in any case) to 1/0
    df["delivered_late"] = df["delivered_late"].str.lower().map({"yes": 1, "no": 0}).astype(int)
    df["returned"] = df["returned"].str.lower().map({"yes": 1, "no": 0}).astype(int)

    # R6: Drop duplicate order_id rows, keeping the first occurrence
    df = df.drop_duplicates(subset=["order_id"], keep="first")

    # R7: Keep whole-number quantities >= 1 and convert to int
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    valid_qty = qty.notna() & (qty >= 1) & (qty % 1 == 0)
    df = df.loc[valid_qty].copy()
    df["quantity"] = qty.loc[df.index].astype(int)

    # R8: Add revenue = quantity * unit_price (int), keep original column order + revenue, reset index
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype(int)
    df = df[orig_cols + ["revenue"]].reset_index(drop=True)
    return df


# AI-assisted (Gemini), checked by me
def kpis(df):
    """Compute core order, customer, revenue, delivery, and return KPIs."""
    total_orders = int(len(df))
    unique_customers = int(df["customer_id"].nunique())
    total_revenue = int(df["revenue"].sum())
    aov = round(total_revenue / total_orders, 2)

    orders_per_customer = df.groupby("customer_id").size()
    repeat_customer_pct = round(float((orders_per_customer >= 2).mean() * 100), 1)
    late_pct = round(float(df["delivered_late"].mean() * 100), 1)
    return_pct = round(float(df["returned"].mean() * 100), 1)

    return {
        "orders": total_orders,
        "customers": unique_customers,
        "revenue": total_revenue,
        "aov": aov,
        "repeat_customer_pct": repeat_customer_pct,
        "late_pct": late_pct,
        "return_pct": return_pct,
    }


# AI-assisted (Gemini), checked by me
def late_rate_table(df):
    """Return late-delivery % by courier (A-Z) across zones plus overall 'All' column."""
    zones = ["Tamil Nadu", "Other South", "Rest of India"]
    table = (
        df.groupby(["courier", "zone"])["delivered_late"]
        .mean()
        .mul(100)
        .unstack("zone")
        .reindex(columns=zones)
    )
    table["All"] = df.groupby("courier")["delivered_late"].mean().mul(100)
    return table.sort_index().round(1)


def run_queries(df, sql_path="queries.sql"):
    """Load df into an in-memory SQLite table called orders and run every -- name: query in sql_path."""
    con = sqlite3.connect(":memory:")
    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)
    results, name, lines = {}, None, []
    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)
    con.close()
    return results


# AI-assisted (Gemini), checked by me
def _save_charts(clean, late_tbl, out_dir):
    """Generate and save monthly_revenue.png and late_by_courier.png."""
    # Chart 1: Monthly revenue bar chart
    monthly = (
        clean.assign(month=clean["order_date"].dt.strftime("%Y-%m"))
        .groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(monthly["month"], monthly["revenue"], color="#2b5c8f")
    ax.set_title("Monthly Revenue (2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    fig.savefig(out_dir / "monthly_revenue.png", dpi=150)
    plt.close(fig)

    # Chart 2: Late delivery % by zone and courier (including 'All')
    fig, ax = plt.subplots(figsize=(8, 4.5))
    late_tbl.T.plot(kind="bar", ax=ax, color=["#d95f02", "#1b9e77"])
    ax.set_title("Late Delivery Rate (%) by Zone and Courier (Simpson's Paradox)")
    ax.set_xlabel("Delivery Zone")
    ax.set_ylabel("Late Deliveries (%)")
    ax.legend(title="Courier")
    plt.xticks(rotation=0)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", fontsize=8, padding=2)
    plt.tight_layout()
    fig.savefig(out_dir / "late_by_courier.png", dpi=150)
    plt.close(fig)


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """Run Task 1 cleaning, KPI printing, SQL queries, and output generation."""
    if argv is None:
        argv = sys.argv[1:]
    path = argv[0] if argv else "data/orders.csv"

    raw = load_raw(path)
    clean = clean_orders(raw)
    metrics = kpis(clean)
    late_tbl = late_rate_table(clean)

    if Path("queries.sql").exists():
        run_queries(clean, "queries.sql")

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(clean)}")
    print(f"Revenue: Rs {metrics['revenue']}")
    print(f"Average order value: Rs {metrics['aov']:.2f}")
    print(f"Repeat customers: {metrics['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {metrics['late_pct']:.1f}%")

    out_dir = Path("out")
    out_dir.mkdir(parents=True, exist_ok=True)

    clean_export = clean.copy()
    clean_export["order_date"] = clean_export["order_date"].dt.strftime("%Y-%m-%d")
    clean_export.to_csv(out_dir / "orders_clean.csv", index=False)

    _save_charts(clean, late_tbl, out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())