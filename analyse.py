"""
Retail Data Analysis Script
Reads data.csv, cleans it, computes statistics, generates charts,
and writes results to analysis_results.json for the HTML report.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import io, base64, json, warnings
warnings.filterwarnings("ignore")

# ── Helpers ──────────────────────────────────────────────────────────────────

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return "data:image/png;base64," + base64.b64encode(buf.read()).decode()

PALETTE = ["#3b82d4", "#7c5cd8", "#e55c5c", "#f59e0b", "#10b981",
           "#64748b", "#ec4899", "#06b6d4", "#84cc16", "#f97316"]

# ── Load ─────────────────────────────────────────────────────────────────────

print("Loading data …")
df = pd.read_csv("data.csv", dtype={"Invoice": str, "StockCode": str, "Customer ID": str})
raw_rows = len(df)

# ── Clean ─────────────────────────────────────────────────────────────────────

print("Cleaning …")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Description"] = df["Description"].str.strip()

# Remove cancelled orders (Invoice starts with 'C') and negative quantities
cancelled_count = df["Invoice"].str.startswith("C").sum()
df_clean = df[~df["Invoice"].str.startswith("C")].copy()
df_clean = df_clean[df_clean["Quantity"] > 0]
df_clean = df_clean[df_clean["Price"] > 0]

# Drop rows with missing description
df_clean = df_clean.dropna(subset=["Description"])

# Remove known non-product stock codes
non_products = {"POST", "D", "DOT", "M", "S", "AMAZONFEE", "BANK CHARGES", "CRUK"}
df_clean = df_clean[~df_clean["StockCode"].isin(non_products)]

clean_rows = len(df_clean)

# Revenue column
df_clean["Revenue"] = df_clean["Quantity"] * df_clean["Price"]

# Time features
df_clean["Year"]  = df_clean["InvoiceDate"].dt.year
df_clean["Month"] = df_clean["InvoiceDate"].dt.month
df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M").astype(str)
df_clean["DayOfWeek"] = df_clean["InvoiceDate"].dt.day_name()

print(f"Raw rows: {raw_rows:,}  |  Clean rows: {clean_rows:,}  |  Cancelled: {cancelled_count:,}")

# ── Summary Stats ─────────────────────────────────────────────────────────────

total_revenue   = df_clean["Revenue"].sum()
total_orders    = df_clean["Invoice"].nunique()
total_customers = df_clean["Customer ID"].nunique()
total_products  = df_clean["StockCode"].nunique()
avg_order_value = df_clean.groupby("Invoice")["Revenue"].sum().mean()
total_items_sold= df_clean["Quantity"].sum()

stats = {
    "total_revenue":     round(total_revenue, 2),
    "total_orders":      int(total_orders),
    "total_customers":   int(total_customers),
    "total_products":    int(total_products),
    "avg_order_value":   round(avg_order_value, 2),
    "total_items_sold":  int(total_items_sold),
    "raw_rows":          int(raw_rows),
    "clean_rows":        int(clean_rows),
    "cancelled_orders":  int(cancelled_count),
    "date_range_start":  str(df_clean["InvoiceDate"].min().date()),
    "date_range_end":    str(df_clean["InvoiceDate"].max().date()),
}

print("Stats computed.")

# ── Chart 1: Monthly Revenue ──────────────────────────────────────────────────

print("Chart 1: Monthly Revenue …")
monthly = df_clean.groupby("YearMonth")["Revenue"].sum().reset_index()
monthly = monthly.sort_values("YearMonth")

fig, ax = plt.subplots(figsize=(12, 4))
ax.bar(monthly["YearMonth"], monthly["Revenue"] / 1000, color=PALETTE[0], alpha=0.85)
ax.set_title("Monthly Revenue", fontsize=14, fontweight="bold", pad=10)
ax.set_ylabel("Revenue (£ thousands)")
ax.set_xlabel("Month")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}K"))
plt.xticks(rotation=45, ha="right", fontsize=8)
plt.tight_layout()
chart_monthly_revenue = fig_to_b64(fig)

# ── Chart 2: Top 10 Countries by Revenue ─────────────────────────────────────

print("Chart 2: Top Countries …")
country_rev = (df_clean.groupby("Country")["Revenue"]
               .sum().sort_values(ascending=False).head(10))

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(country_rev.index[::-1], country_rev.values[::-1] / 1000,
               color=PALETTE[:10][::-1])
ax.set_title("Top 10 Countries by Revenue", fontsize=14, fontweight="bold", pad=10)
ax.set_xlabel("Revenue (£ thousands)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}K"))
for bar, val in zip(bars, country_rev.values[::-1]):
    ax.text(bar.get_width() + max(country_rev.values) * 0.005,
            bar.get_y() + bar.get_height() / 2,
            f"£{val/1000:,.1f}K", va="center", fontsize=8)
plt.tight_layout()
chart_top_countries = fig_to_b64(fig)

# ── Chart 3: Top 10 Products by Revenue ──────────────────────────────────────

print("Chart 3: Top Products …")
prod_rev = (df_clean.groupby("Description")["Revenue"]
            .sum().sort_values(ascending=False).head(10))
labels = [t[:40] for t in prod_rev.index]

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(labels[::-1], prod_rev.values[::-1] / 1000,
               color=PALETTE[1])
ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold", pad=10)
ax.set_xlabel("Revenue (£ thousands)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}K"))
plt.tight_layout()
chart_top_products = fig_to_b64(fig)

# ── Chart 4: Top 10 Products by Quantity Sold ────────────────────────────────

print("Chart 4: Top Products by Qty …")
prod_qty = (df_clean.groupby("Description")["Quantity"]
            .sum().sort_values(ascending=False).head(10))
labels_qty = [t[:40] for t in prod_qty.index]

fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(labels_qty[::-1], prod_qty.values[::-1],
        color=PALETTE[2])
ax.set_title("Top 10 Products by Units Sold", fontsize=14, fontweight="bold", pad=10)
ax.set_xlabel("Units Sold")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
plt.tight_layout()
chart_top_products_qty = fig_to_b64(fig)

# ── Chart 5: Sales by Day of Week ─────────────────────────────────────────────

print("Chart 5: Day of Week …")
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dow = df_clean.groupby("DayOfWeek")["Revenue"].sum().reindex(dow_order)

fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(dow.index, dow.values / 1000, color=PALETTE[3], alpha=0.9)
ax.set_title("Revenue by Day of Week", fontsize=14, fontweight="bold", pad=10)
ax.set_ylabel("Revenue (£ thousands)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}K"))
plt.tight_layout()
chart_dow = fig_to_b64(fig)

# ── Chart 6: Customer Spending Distribution ───────────────────────────────────

print("Chart 6: Customer Spending …")
cust_spend = df_clean.groupby("Customer ID")["Revenue"].sum()
cust_spend_clipped = cust_spend.clip(upper=cust_spend.quantile(0.99))

fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(cust_spend_clipped, bins=60, color=PALETTE[4], edgecolor="white", alpha=0.85)
ax.set_title("Customer Spending Distribution (clipped at 99th pct)", fontsize=13,
             fontweight="bold", pad=10)
ax.set_xlabel("Total Spend (£)")
ax.set_ylabel("Number of Customers")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:,.0f}"))
plt.tight_layout()
chart_cust_dist = fig_to_b64(fig)

# ── Chart 7: Monthly Orders Count ────────────────────────────────────────────

print("Chart 7: Monthly Orders …")
monthly_orders = df_clean.groupby("YearMonth")["Invoice"].nunique().reset_index()
monthly_orders = monthly_orders.sort_values("YearMonth")

fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(monthly_orders["YearMonth"], monthly_orders["Invoice"],
        color=PALETTE[6], marker="o", linewidth=2, markersize=5)
ax.fill_between(monthly_orders["YearMonth"], monthly_orders["Invoice"],
                alpha=0.15, color=PALETTE[6])
ax.set_title("Monthly Number of Orders", fontsize=14, fontweight="bold", pad=10)
ax.set_ylabel("Number of Orders")
ax.set_xlabel("Month")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
plt.xticks(rotation=45, ha="right", fontsize=8)
plt.tight_layout()
chart_monthly_orders = fig_to_b64(fig)

# ── Table: Top Countries ──────────────────────────────────────────────────────

country_table = (df_clean.groupby("Country")
                 .agg(Revenue=("Revenue","sum"),
                      Orders=("Invoice","nunique"),
                      Customers=("Customer ID","nunique"))
                 .sort_values("Revenue", ascending=False)
                 .head(15)
                 .reset_index())
country_table["Revenue"] = country_table["Revenue"].round(2)
country_table_data = country_table.to_dict(orient="records")

# ── Table: Top Products ───────────────────────────────────────────────────────

prod_table = (df_clean.groupby("Description")
              .agg(Revenue=("Revenue","sum"),
                   UnitsSold=("Quantity","sum"),
                   AvgPrice=("Price","mean"))
              .sort_values("Revenue", ascending=False)
              .head(15)
              .reset_index())
prod_table["Revenue"]  = prod_table["Revenue"].round(2)
prod_table["AvgPrice"] = prod_table["AvgPrice"].round(2)
prod_table_data = prod_table.to_dict(orient="records")

# ── Assemble Result ───────────────────────────────────────────────────────────

result = {
    "stats": stats,
    "charts": {
        "monthly_revenue":   chart_monthly_revenue,
        "top_countries":     chart_top_countries,
        "top_products":      chart_top_products,
        "top_products_qty":  chart_top_products_qty,
        "day_of_week":       chart_dow,
        "cust_distribution": chart_cust_dist,
        "monthly_orders":    chart_monthly_orders,
    },
    "tables": {
        "top_countries": country_table_data,
        "top_products":  prod_table_data,
    }
}

with open("analysis_results.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False)

print("Done! analysis_results.json written.")
