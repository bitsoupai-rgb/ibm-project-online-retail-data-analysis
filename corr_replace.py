"""
Replace box plots in correlation section with scatter/line/grouped-bar alternatives.
Regenerates: box_dow_rev → scatter_dow_rev (jitter strip)
             box_month_rev → line_month_rev (mean revenue line)
             bar_hour_rev  → scatter_hour_qty (hour vs qty scatter)
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import io, base64, json, warnings
warnings.filterwarnings("ignore")

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return "data:image/png;base64," + base64.b64encode(buf.read()).decode()

NAVY  = "#002147"
ROYAL = "#003580"
GOLD  = "#C9A84C"

# ── Load & clean ──────────────────────────────────────────────────────────────
print("Loading...")
df = pd.read_csv("data.csv", dtype={"Invoice": str, "StockCode": str, "Customer ID": str})
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Description"]  = df["Description"].str.strip()
df = df.drop_duplicates()
df = df[~df["Invoice"].str.startswith("C")]
df = df[df["Quantity"] > 0]
df = df[df["Price"] > 0]
NON_PROD = {"POST","D","DOT","M","S","AMAZONFEE","BANK CHARGES","CRUK","m",
            "DCGSSBOY","DCGSSGIRL","PADS","C2","ADJUST","gift_0001_20",
            "gift_0001_30","gift_0001_10","TEST001","DCGS0058","DCGS0076","DCGS0003","B"}
df = df[~df["StockCode"].isin(NON_PROD)]
df = df.dropna(subset=["Description"])
df["Revenue"]   = df["Quantity"] * df["Price"]
df["Hour"]      = df["InvoiceDate"].dt.hour
df["DayOfWeek"] = df["InvoiceDate"].dt.dayofweek   # 0=Mon
df["Month"]     = df["InvoiceDate"].dt.month
q99_rev = df["Revenue"].quantile(0.99)
q99_qty = df["Quantity"].quantile(0.99)
print(f"Clean rows: {len(df):,}")

charts_new = {}

# ════════════════════════════════════════════════════════════
#  5b. STRIP SCATTER – Revenue by Day of Week
#      (jittered dots + mean marker; replaces box plot)
# ════════════════════════════════════════════════════════════
print("Strip scatter DoW vs Revenue...")
dow_labels = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
samp_dow = df[["DayOfWeek","Revenue"]].sample(n=5000, random_state=7)
samp_dow = samp_dow[samp_dow["Revenue"] <= q99_rev]

fig, ax = plt.subplots(figsize=(10, 5))
dow_colors = ["#3366b8","#3366b8","#3366b8",GOLD,"#3366b8","#94a3b8","#64748b"]
for d_idx in range(7):
    pts = samp_dow[samp_dow["DayOfWeek"] == d_idx]["Revenue"].values
    if len(pts) == 0:
        continue
    jitter = np.random.default_rng(d_idx).uniform(-0.25, 0.25, size=len(pts))
    ax.scatter(d_idx + jitter, pts, s=5, alpha=0.25,
               color=dow_colors[d_idx], linewidths=0)
    mean_val = df[df["DayOfWeek"] == d_idx]["Revenue"].mean()
    ax.plot(d_idx, mean_val, "D", markersize=10,
            color=GOLD if d_idx == 3 else NAVY,
            markeredgecolor="white", markeredgewidth=1.2, zorder=5)
    ax.text(d_idx, mean_val + q99_rev * 0.03, f"£{mean_val:.0f}",
            ha="center", fontsize=8, color=NAVY, fontweight="bold")

ax.set_xticks(range(7))
ax.set_xticklabels(dow_labels, fontsize=10)
ax.set_title("Revenue per Line by Day of Week — Jitter Scatter (Thursday highlighted)",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_ylabel("Revenue per Line (£)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.spines[["top","right"]].set_visible(False)
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0],[0], marker="D", color="w", markerfacecolor=GOLD, markersize=9, label="Thursday mean"),
    Line2D([0],[0], marker="D", color="w", markerfacecolor=NAVY, markersize=9, label="Other day mean"),
]
ax.legend(handles=legend_elements, fontsize=9)
plt.tight_layout()
charts_new["scatter_dow_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════
#  6b. LINE CHART – Mean Revenue & Mean Quantity by Month
#      (dual-axis line; replaces box plot)
# ════════════════════════════════════════════════════════════
print("Dual-axis line Month vs Revenue+Qty...")
mon_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
monthly_stats = df.groupby("Month").agg(
    mean_rev=("Revenue",  "mean"),
    mean_qty=("Quantity", "mean"),
    n_lines =("Revenue",  "count"),
).reindex(range(1,13))

fig, ax1 = plt.subplots(figsize=(11, 5))
ax2 = ax1.twinx()

line1, = ax1.plot(range(12), monthly_stats["mean_rev"].values,
                  color=ROYAL, marker="o", linewidth=2.2, markersize=7,
                  label="Mean Revenue per Line (£)")
ax1.fill_between(range(12), monthly_stats["mean_rev"].values,
                 alpha=0.12, color=ROYAL)

line2, = ax2.plot(range(12), monthly_stats["mean_qty"].values,
                  color=GOLD, marker="s", linewidth=2.2, markersize=7,
                  linestyle="--", label="Mean Quantity per Line")

# shade Q4
for m in [9, 10, 11]:
    ax1.axvspan(m - 0.5, m + 0.5, alpha=0.07, color=GOLD)

ax1.set_xticks(range(12))
ax1.set_xticklabels(mon_labels, fontsize=9)
ax1.set_ylabel("Mean Revenue per Line (£)", color=ROYAL)
ax2.set_ylabel("Mean Quantity per Line", color=GOLD)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.1f}"))
ax1.tick_params(axis="y", colors=ROYAL)
ax2.tick_params(axis="y", colors=GOLD)
ax1.set_title("Mean Revenue & Mean Quantity per Line — by Month (Q4 shaded)",
              fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax1.spines[["top","right"]].set_visible(False)
ax2.spines[["top","left"]].set_visible(False)
lines = [line1, line2]
ax1.legend(lines, [l.get_label() for l in lines], fontsize=9, loc="upper left")
plt.tight_layout()
charts_new["line_month_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════
#  7b. SCATTER – Hour of Day vs Quantity (sample)
#      coloured by Revenue; replaces mean bar
# ════════════════════════════════════════════════════════════
print("Scatter Hour vs Quantity...")
samp_hr = df[["Hour","Quantity","Revenue","Price"]].sample(n=15000, random_state=42)
samp_hr = samp_hr[samp_hr["Quantity"] <= q99_qty]

fig, ax = plt.subplots(figsize=(11, 5))
sc = ax.scatter(samp_hr["Hour"], samp_hr["Quantity"],
                c=samp_hr["Revenue"].clip(upper=q99_rev),
                cmap="YlOrRd", alpha=0.3, s=10, linewidths=0)
cbar = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.02)
cbar.set_label("Revenue per Line (£)", fontsize=9)

# overlay mean quantity per hour
mean_qty_hr = df.groupby("Hour")["Quantity"].mean()
ax.plot(mean_qty_hr.index, mean_qty_hr.values,
        color=NAVY, linewidth=2.2, marker="o", markersize=6,
        label="Mean Quantity", zorder=5)

ax.set_xticks(range(0, 24))
ax.set_title("Hour of Day vs Quantity — Scatter (colour = Revenue, line = mean qty)",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Quantity per Line")
ax.spines[["top","right"]].set_visible(False)
ax.legend(fontsize=9)
plt.tight_layout()
charts_new["scatter_hour_qty"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════
#  Save back to _chart_data.json
# ════════════════════════════════════════════════════════════
with open("_chart_data.json", encoding="utf-8") as f:
    data = json.load(f)

data["correlations"].update(charts_new)

with open("_chart_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
print("Done — 3 replacement charts saved.")
