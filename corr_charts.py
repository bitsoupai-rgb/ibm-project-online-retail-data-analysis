"""
Generate correlation analysis charts and stats, append to _chart_data.json.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.colors import LinearSegmentedColormap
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

df["Revenue"]    = df["Quantity"] * df["Price"]
df["Hour"]       = df["InvoiceDate"].dt.hour
df["DayOfWeek"]  = df["InvoiceDate"].dt.dayofweek   # 0=Mon
df["Month"]      = df["InvoiceDate"].dt.month
df["IsWeekend"]  = (df["DayOfWeek"] >= 5).astype(int)
print(f"Clean rows: {len(df):,}")

charts = {}

# ════════════════════════════════════════════════════════════════════════════
#  1. PEARSON CORRELATION HEATMAP  (numerical cols)
# ════════════════════════════════════════════════════════════════════════════
print("Heatmap...")
num_cols = ["Quantity", "Price", "Revenue", "Hour", "DayOfWeek", "Month"]
corr = df[num_cols].corr(method="pearson").round(3)

# Custom diverging colormap: navy → white → gold
cmap = LinearSegmentedColormap.from_list(
    "navy_gold", ["#003580", "#6b8ed4", "#ffffff", "#e8c96a", "#C9A84C"], N=256
)

fig, ax = plt.subplots(figsize=(8, 6))
n = len(num_cols)
im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1, aspect="auto")

ax.set_xticks(range(n)); ax.set_xticklabels(num_cols, rotation=35, ha="right", fontsize=10)
ax.set_yticks(range(n)); ax.set_yticklabels(num_cols, fontsize=10)

for i in range(n):
    for j in range(n):
        val = corr.values[i, j]
        color = "white" if abs(val) > 0.4 else "#1f2328"
        ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                fontsize=11, fontweight="bold", color=color)

cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label("Pearson r", fontsize=9)
ax.set_title("Pearson Correlation Matrix — Numerical Features",
             fontsize=13, fontweight="bold", color=NAVY, pad=12)
ax.spines[["top","right","bottom","left"]].set_visible(False)
plt.tight_layout()
charts["corr_heatmap"] = fig_to_b64(fig)

# Save correlation values for the HTML table
corr_table_rows = ""
for col in num_cols:
    corr_table_rows += f"<tr><td><strong>{col}</strong></td>"
    for col2 in num_cols:
        val = corr.loc[col, col2]
        if col == col2:
            bg = "#002147"; color = "#C9A84C"; fw = "bold"
        elif abs(val) >= 0.5:
            bg = "#fef3c7"; color = "#b45309"; fw = "bold"
        elif abs(val) >= 0.2:
            bg = "#f0f4ff"; color = "#3b5fc0"; fw = "600"
        else:
            bg = "transparent"; color = "#374151"; fw = "normal"
        corr_table_rows += (f'<td style="background:{bg};color:{color};'
                            f'font-weight:{fw};text-align:center">{val:.3f}</td>')
    corr_table_rows += "</tr>"

# ════════════════════════════════════════════════════════════════════════════
#  2. SCATTER: Quantity vs Revenue  (clipped at 99th pct)
# ════════════════════════════════════════════════════════════════════════════
print("Scatter Qty vs Revenue...")
q99_qty = df["Quantity"].quantile(0.99)
q99_rev = df["Revenue"].quantile(0.99)
samp = df[["Quantity","Revenue","Price"]].sample(n=15000, random_state=42)
samp_clip = samp[(samp["Quantity"] <= q99_qty) & (samp["Revenue"] <= q99_rev)]

fig, ax = plt.subplots(figsize=(8, 5))
sc = ax.scatter(samp_clip["Quantity"], samp_clip["Revenue"],
                c=samp_clip["Price"], cmap="YlOrRd",
                alpha=0.35, s=12, linewidths=0)
cbar = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.02)
cbar.set_label("Unit Price (£)", fontsize=9)
# regression line
z = np.polyfit(samp_clip["Quantity"], samp_clip["Revenue"], 1)
p = np.poly1d(z)
x_line = np.linspace(samp_clip["Quantity"].min(), samp_clip["Quantity"].max(), 200)
ax.plot(x_line, p(x_line), color=NAVY, linewidth=2, linestyle="--", label="Trend line")
ax.set_xlabel("Quantity per Line Item")
ax.set_ylabel("Revenue per Line Item (£)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.set_title("Quantity vs Revenue (colour = Unit Price) — 15K sample",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.spines[["top","right"]].set_visible(False)
ax.legend(fontsize=9)
r_qty_rev = round(float(corr.loc["Quantity","Revenue"]), 3)
ax.text(0.98, 0.04, f"Pearson r = {r_qty_rev}", transform=ax.transAxes,
        ha="right", fontsize=10, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#fff7ed", edgecolor=GOLD))
plt.tight_layout()
charts["scatter_qty_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  3. SCATTER: Price vs Revenue (clipped)
# ════════════════════════════════════════════════════════════════════════════
print("Scatter Price vs Revenue...")
q99_price = df["Price"].quantile(0.99)
samp2 = df[["Price","Revenue","Quantity"]].sample(n=15000, random_state=99)
samp2_clip = samp2[(samp2["Price"] <= q99_price) & (samp2["Revenue"] <= q99_rev)]

fig, ax = plt.subplots(figsize=(8, 5))
sc2 = ax.scatter(samp2_clip["Price"], samp2_clip["Revenue"],
                 c=samp2_clip["Quantity"], cmap="Blues",
                 alpha=0.35, s=12, linewidths=0)
cbar2 = fig.colorbar(sc2, ax=ax, fraction=0.03, pad=0.02)
cbar2.set_label("Quantity", fontsize=9)
z2 = np.polyfit(samp2_clip["Price"], samp2_clip["Revenue"], 1)
p2 = np.poly1d(z2)
x_line2 = np.linspace(samp2_clip["Price"].min(), samp2_clip["Price"].max(), 200)
ax.plot(x_line2, p2(x_line2), color=NAVY, linewidth=2, linestyle="--", label="Trend line")
ax.set_xlabel("Unit Price (£)")
ax.set_ylabel("Revenue per Line Item (£)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.set_title("Unit Price vs Revenue (colour = Quantity) — 15K sample",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.spines[["top","right"]].set_visible(False)
ax.legend(fontsize=9)
r_price_rev = round(float(corr.loc["Price","Revenue"]), 3)
ax.text(0.98, 0.04, f"Pearson r = {r_price_rev}", transform=ax.transAxes,
        ha="right", fontsize=10, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#fff7ed", edgecolor=GOLD))
plt.tight_layout()
charts["scatter_price_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  4. BOX: Revenue by Day of Week
# ════════════════════════════════════════════════════════════════════════════
print("Box Revenue by DoW...")
dow_labels = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
dow_data   = [df[df["DayOfWeek"]==i]["Revenue"].clip(upper=q99_rev).values for i in range(7)]

fig, ax = plt.subplots(figsize=(10, 5))
bp = ax.boxplot(dow_data, patch_artist=True, widths=0.5,
                medianprops=dict(color=GOLD, linewidth=2.5),
                whiskerprops=dict(color=NAVY, linewidth=1.2),
                capprops=dict(color=NAVY, linewidth=1.2),
                flierprops=dict(marker=".", color=ROYAL, alpha=0.2, markersize=3))
colors_dow = ["#003580","#1a4d9e","#3366b8","#C9A84C","#3366b8","#94a3b8","#64748b"]
for patch, c in zip(bp["boxes"], colors_dow):
    patch.set_facecolor(c); patch.set_alpha(0.75)
ax.set_xticklabels(dow_labels, fontsize=10)
ax.set_title("Revenue per Line by Day of Week (DayOfWeek vs Revenue)",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_ylabel("Revenue per Line (£)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.spines[["top","right"]].set_visible(False)

# overlay means
means = [np.mean(d) for d in dow_data]
ax.plot(range(1, 8), means, "D", color=GOLD, markersize=7, zorder=5, label="Mean")
ax.legend(fontsize=9)
plt.tight_layout()
charts["box_dow_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  5. BOX: Revenue by Month
# ════════════════════════════════════════════════════════════════════════════
print("Box Revenue by Month...")
mon_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
mon_data   = [df[df["Month"]==i]["Revenue"].clip(upper=q99_rev).values for i in range(1,13)]

fig, ax = plt.subplots(figsize=(12, 5))
bp2 = ax.boxplot(mon_data, patch_artist=True, widths=0.55,
                 medianprops=dict(color=GOLD, linewidth=2.5),
                 whiskerprops=dict(color=NAVY, linewidth=1.1),
                 capprops=dict(color=NAVY, linewidth=1.1),
                 flierprops=dict(marker=".", color=ROYAL, alpha=0.2, markersize=3))
q4_months = {10, 11, 12}
for i, (patch, lbl) in enumerate(zip(bp2["boxes"], mon_labels)):
    patch.set_facecolor(GOLD if (i+1) in q4_months else ROYAL)
    patch.set_alpha(0.75)
ax.set_xticklabels(mon_labels, fontsize=9)
ax.set_title("Revenue per Line by Month (Month vs Revenue)",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_ylabel("Revenue per Line (£)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.spines[["top","right"]].set_visible(False)
means_mon = [np.mean(d) for d in mon_data]
ax.plot(range(1, 13), means_mon, "D", color=GOLD, markersize=7, zorder=5, label="Mean")
ax.legend(fontsize=9)
plt.tight_layout()
charts["box_month_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  6. BAR: Mean Revenue by Hour
# ════════════════════════════════════════════════════════════════════════════
print("Mean Revenue by Hour...")
hour_rev = df.groupby("Hour")["Revenue"].mean().reindex(range(24), fill_value=0)

fig, ax = plt.subplots(figsize=(11, 4))
bar_colors = [GOLD if 10 <= h <= 15 else ROYAL for h in range(24)]
ax.bar(range(24), hour_rev.values, color=bar_colors, edgecolor="white", linewidth=0.3, alpha=0.9)
ax.set_xticks(range(24))
ax.set_title("Mean Revenue per Line by Hour of Day (Hour vs Revenue)",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Mean Revenue (£)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}"))
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
charts["bar_hour_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  7. PAIR CORR BAR: sorted absolute correlation with Revenue
# ════════════════════════════════════════════════════════════════════════════
print("Correlation bar with Revenue...")
corr_rev = corr["Revenue"].drop("Revenue").abs().sort_values(ascending=True)
bar_colors2 = [GOLD if v >= 0.5 else (ROYAL if v >= 0.2 else "#94a3b8") for v in corr_rev.values]

fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(corr_rev.index, corr_rev.values, color=bar_colors2, edgecolor="white")
ax.set_title("|Pearson r| with Revenue — Feature Importance",
             fontsize=12, fontweight="bold", color=NAVY, pad=8)
ax.set_xlabel("|Pearson r|")
ax.axvline(0.5, color=GOLD,  linewidth=1.5, linestyle="--", label="Strong (0.5)")
ax.axvline(0.2, color=ROYAL, linewidth=1.5, linestyle="--", label="Moderate (0.2)")
for i, (v, lbl) in enumerate(zip(corr_rev.values, corr_rev.index)):
    ax.text(v + 0.005, i, f"{v:.3f}", va="center", fontsize=10, color="#374151")
ax.set_xlim(0, 1.1)
ax.spines[["top","right"]].set_visible(False)
ax.legend(fontsize=9)
plt.tight_layout()
charts["corr_bar_rev"] = fig_to_b64(fig)

# ════════════════════════════════════════════════════════════════════════════
#  Collect key pair correlations for the insight cards
# ════════════════════════════════════════════════════════════════════════════
pair_stats = {
    "qty_rev":      round(float(corr.loc["Quantity","Revenue"]),  3),
    "price_rev":    round(float(corr.loc["Price","Revenue"]),     3),
    "qty_price":    round(float(corr.loc["Quantity","Price"]),    3),
    "hour_rev":     round(float(corr.loc["Hour","Revenue"]),      3),
    "month_rev":    round(float(corr.loc["Month","Revenue"]),     3),
    "dow_rev":      round(float(corr.loc["DayOfWeek","Revenue"]), 3),
}
print("Pair stats:", pair_stats)

# ════════════════════════════════════════════════════════════════════════════
#  Save
# ════════════════════════════════════════════════════════════════════════════
with open("_chart_data.json", encoding="utf-8") as f:
    data = json.load(f)

data["correlations"]   = charts
data["corr_table_rows"] = corr_table_rows
data["pair_stats"]     = pair_stats
data["corr_num_cols"]  = num_cols

with open("_chart_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
print("Done — correlations saved.")
