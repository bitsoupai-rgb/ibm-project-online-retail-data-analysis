import pandas as pd
import json

df = pd.read_csv('data.csv', dtype={'Invoice': str, 'StockCode': str, 'Customer ID': str})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
raw = len(df)

steps = []

# Step 1 – Exact duplicates
before = len(df)
df = df.drop_duplicates()
after = len(df)
steps.append({
    "id": "s1",
    "name": "Duplicate Rows",
    "issue": "34,335 exact duplicate rows — same Invoice, StockCode, Quantity, Price, Date and Customer.",
    "action": "Removed all duplicate rows keeping the first occurrence.",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "high"
})

# Step 2 – Cancelled invoices (C-prefix)
before = len(df)
df = df[~df['Invoice'].str.startswith('C')]
after = len(df)
steps.append({
    "id": "s2",
    "name": "Cancelled Invoices",
    "issue": "19,494 rows with Invoice starting with 'C' are return/cancellation transactions, not actual sales.",
    "action": "Removed all cancellation rows — these are refunds, not forward revenue.",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "high"
})

# Step 3 – Negative / zero Quantity
before = len(df)
df = df[df['Quantity'] > 0]
after = len(df)
steps.append({
    "id": "s3",
    "name": "Negative / Zero Quantity",
    "issue": "Rows with Quantity ≤ 0 represent stock adjustments, damages, lost items or test entries.",
    "action": "Removed all rows where Quantity ≤ 0.",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "high"
})

# Step 4 – Zero / negative Price
before = len(df)
df = df[df['Price'] > 0]
after = len(df)
steps.append({
    "id": "s4",
    "name": "Zero / Negative Price",
    "issue": "6,202 rows have Price = 0 (stock moves, damages, test entries) and 5 rows have negative Price.",
    "action": "Removed all rows where Price ≤ 0.",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "medium"
})

# Step 5 – Non-product stock codes
NON_PROD = {'POST','D','DOT','M','S','AMAZONFEE','BANK CHARGES','CRUK','m',
            'DCGSSBOY','DCGSSGIRL','PADS','C2','ADJUST','gift_0001_20',
            'gift_0001_30','gift_0001_10','TEST001','DCGS0058','DCGS0076','DCGS0003','B'}
before = len(df)
df = df[~df['StockCode'].isin(NON_PROD)]
after = len(df)
steps.append({
    "id": "s5",
    "name": "Non-Product Stock Codes",
    "issue": "Rows with stock codes like POST, DOT, M, AMAZONFEE, BANK CHARGES represent postage, discounts, fees and manual adjustments — not actual products.",
    "action": "Removed rows with known non-product stock codes (22 codes identified).",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "medium"
})

# Step 6 – Missing Description
before = len(df)
df = df.dropna(subset=['Description'])
after = len(df)
steps.append({
    "id": "s6",
    "name": "Missing Description",
    "issue": "4,382 rows have no product description — these are unidentifiable entries.",
    "action": "Removed rows with null Description after prior steps reduced this count.",
    "before": before,
    "after": after,
    "removed": before - after,
    "severity": "low"
})

# Step 7 – Description whitespace
before_ws = df['Description'].str.startswith(' ').sum() + df['Description'].str.endswith(' ').sum()
df['Description'] = df['Description'].str.strip()
after_ws = df['Description'].str.startswith(' ').sum() + df['Description'].str.endswith(' ').sum()
steps.append({
    "id": "s7",
    "name": "Description Whitespace",
    "issue": f"213,819 description values had leading or trailing whitespace (e.g. ' WHITE CHERRY LIGHTS'), causing duplicate product names.",
    "action": "Applied .str.strip() to Description column — standardised all product names.",
    "before": None,
    "after": None,
    "removed": None,
    "fixed": int(before_ws),
    "severity": "low",
    "type": "fix"
})

# Step 8 – Missing Customer ID (flag only — do NOT drop)
missing_cid = df['Customer ID'].isnull().sum()
steps.append({
    "id": "s8",
    "name": "Missing Customer ID",
    "issue": f"{missing_cid:,} rows ({missing_cid/len(df)*100:.1f}% of clean data) have no Customer ID — likely guest/anonymous purchases.",
    "action": "Rows kept for revenue analysis but excluded from customer-level analysis (RFM, segmentation).",
    "before": None,
    "after": None,
    "removed": None,
    "severity": "info",
    "type": "flag"
})

clean_rows = len(df)
total_removed = raw - clean_rows

result = {
    "raw": raw,
    "clean": clean_rows,
    "total_removed": total_removed,
    "steps": steps
}
print(f"Raw: {raw:,}  Clean: {clean_rows:,}  Removed: {total_removed:,}")
for s in steps:
    if s.get('removed') is not None:
        print(f"  {s['name']}: {s['before']:,} -> {s['after']:,}  (-{s['removed']:,})")
    else:
        print(f"  {s['name']}: {'fixed' if s.get('type')=='fix' else 'flagged'}")

with open('cleaning_results.json', 'w') as f:
    import json
    json.dump(result, f)
print("cleaning_results.json written")
