# 🛒 Online Retail Store — Sales Data Analysis

> **MCA Data Analysis Project** · St. Aloysius College · 2026  
> **Student:** Bob Smith &nbsp;|&nbsp; **Roll No:** 21ABC06 &nbsp;|&nbsp; **Year:** 1st Year

---

## 📌 Project Overview

A complete, end-to-end exploratory data analysis of a UK-based online gift retailer's transaction records covering **December 2009 – December 2011** (1,067,371 raw rows). The project produces a fully self-contained interactive HTML report with 9 analytical sections, St. Aloysius University branding, and an AI chat assistant powered by Groq.

**Data Source:** [Kaggle — Online Retail II (UCI)](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)

---

## ✨ Key Findings

| # | Insight | Number |
|---|---------|--------|
| 1 | Top 10% of customers drive | **63.9%** of revenue |
| 2 | Q4 (Oct–Nov) is | **1.51×** the non-Q4 monthly average |
| 3 | Quantity vs Revenue Pearson r | **0.832** (p < 0.0001) |
| 4 | UK revenue share | **~86%** — non-UK growing |
| 5 | Champion customers (RFM) | **1,803** → 75.8% of revenue |

---

## 📂 Project Structure

```
my-project/
│
├── data.csv                  # Raw dataset (Online Retail II)
│
├── analyse.py                # Step 1 — Load, clean, compute KPIs & 7 core charts
├── clean_audit.py            # Step 2 — Full data cleaning audit with before/after counts
├── dist_charts.py            # Step 3 — Distribution charts (histograms + box plots)
├── corr_charts.py            # Step 4 — Correlation analysis (heatmap, scatter, etc.)
├── corr_replace.py           # Step 4b — Replace box plots with scatter alternatives
├── viz_charts.py             # Step 5 — Visualization (line, bar, cohort heatmap, RFM scatter)
├── stats_charts.py           # Step 6 — Statistics (descriptive, CV, CLT, CI, bootstrap, permutation)
├── insights_charts.py        # Step 7 — Insight charts (Pareto, Q4 spike, geo, products, RFM segments)
│
├── build_report.py           # 🏗 Master builder — assembles all charts into report.html
│
├── _chart_data.json          # Intermediate: all base64 charts + computed stats (auto-generated)
├── analysis_results.json     # Legacy intermediate output (from analyse.py)
├── cleaning_results.json     # Cleaning audit output (from clean_audit.py)
│
├── report.html               # 📊 Final deliverable — fully self-contained HTML report
│
├── diagnose.py               # Utility — raw data diagnostic/exploration script
└── README.md                 # This file
```

---

## 🚀 How to Run

### Prerequisites

```bash
pip install pandas numpy matplotlib scipy
```

### Generate the report

Run each script in order, then build the final HTML:

```bash
# 1. Core analysis + 7 charts
python analyse.py

# 2. Detailed cleaning audit
python clean_audit.py

# 3. Distribution charts
python dist_charts.py

# 4. Correlation charts
python corr_charts.py
python corr_replace.py

# 5. Data visualization charts
python viz_charts.py

# 6. Statistics (descriptive, sampling, inferential)
python stats_charts.py

# 7. Insights & conclusion charts
python insights_charts.py

# 8. Build the final HTML report
python build_report.py
```

Then open **`report.html`** in any modern browser.

> ⚡ All scripts are independent and cache results in `_chart_data.json`.  
> Re-running `build_report.py` after any step immediately reflects the new charts.

---

## 📊 Report Sections

The HTML report is a **3-panel layout** (15% nav / 65% content / 20% sidebar) with the following sections:

| # | Section | Contents |
|---|---------|----------|
| 1 | 📋 **About Data** | Dataset description, colour-coded data table (7 rows fixed + scroll), column legend |
| 2 | 🧹 **Data Cleaning** | 7-step cleaning pipeline with before/after counts and funnel chart |
| 3 | 📉 **Distribution** | Histograms + box plots for Quantity, Price, Revenue; categorical/time distributions |
| 4 | 🔗 **Correlation** | Pearson heatmap, scatter plots, feature importance bar, jitter strips, dual-axis line |
| 5 | 📊 **Visualization** | Monthly revenue line, top countries bar, cohort retention heatmap, RFM scatter |
| 6 | 🔬 **Statistics** | Descriptive stats, CV per group, CLT sampling, stratified sample, 95% CI, bootstrap CI, permutation test |
| 7 | 💡 **Insights** | 5 ranked insights (data shows / correlation ≠ cause / so what?), conclusion, recommendations |
| 8 | 🤖 **AI Assistant** | In-browser Groq-powered chat with full analysis context baked in |
| 9 | 🎯 **KPIs** | 6 headline numbers |

---

## 🤖 AI Assistant

The report includes a live AI chat window powered by **Groq** (free & fast):

1. Get a free API key at [console.groq.com/keys](https://console.groq.com/keys)
2. Paste it into the key field in the AI Assistant section
3. Ask any question about the data, findings, or methodology

The AI is pre-loaded with all statistics, correlations, RFM results, cleaning steps, limitations and recommendations computed in this project. The key is used only in your browser and never sent anywhere except Groq's API.

**Example questions:**
- *"Who are the Champions and what should we do with them?"*
- *"What is the most important factor driving revenue and why?"*
- *"How confident are we in the Q4 seasonality finding?"*
- *"What are the main limitations of this analysis?"*

---

## 🧹 Data Cleaning Summary

| Step | Issue | Rows Removed |
|------|-------|-------------|
| 1 | Exact duplicate rows | 34,335 |
| 2 | Cancelled invoices (C-prefix) | 19,104 |
| 3 | Negative / zero Quantity | 3,393 |
| 4 | Zero / negative Price | 2,626 |
| 5 | Non-product stock codes | 4,657 |
| 6 | Description whitespace | 0 (213,819 values fixed) |
| 7 | Missing Customer ID | 0 (kept, flagged) |
| **Total** | **Raw → Clean** | **1,067,371 → 1,003,256** |

---

## 📈 Technical Stack

| Tool | Purpose |
|------|---------|
| **Python 3.x** | All data loading, cleaning, analysis and chart generation |
| **pandas** | Data manipulation and aggregation |
| **numpy** | Numerical operations, sampling, bootstrap |
| **matplotlib** | All charts (histogram, box, scatter, heatmap, line, bar) |
| **scipy** | Confidence intervals, t-tests, permutation test |
| **HTML / CSS** | 3-panel report layout, St. Aloysius branding |
| **JavaScript** | Scroll-spy nav, Groq API integration |
| **Groq API** | LLM chat (`llama3-8b-8192`) — in-browser only |

---

## 🎨 Design

Report uses the **St. Aloysius University** colour palette:

| Token | Hex | Usage |
|-------|-----|-------|
| Navy | `#002147` | Background, headings |
| Royal Blue | `#003580` | Gradients, chart fills |
| Gold | `#C9A84C` | Accents, labels, highlights |

---

## ⚠️ Limitations

- **Data age:** 2009–2011 — not suitable for current business decisions without fresh data
- **Missing Customer IDs:** 22% of rows (243,007) have no customer — excluded from RFM
- **No product categories:** Cannot do category-level trend or margin analysis
- **No acquisition channel:** Cannot calculate marketing ROI
- **UK geographic bias:** 86% of data from UK — non-UK statistics have wide confidence intervals
- **Correlation ≠ causation:** All findings are observational, no A/B tests run

---

## 👤 Author

**Bob Smith**  
Roll No: 21ABC06 · Branch: MCA · Year: 1st Year  
St. Aloysius College · December 2026

---

*Made with [IBM Bob](https://www.ibm.com/products/watsonx-code-assistant)*
