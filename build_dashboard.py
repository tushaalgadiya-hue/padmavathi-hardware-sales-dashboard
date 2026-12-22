"""
Builds index.html (the dashboard) and the CSV copies of the dataset.

Usage (from the repository root):
    python scripts/build_dashboard.py

It re-runs generate_dataset.py (same seed, so the same bills every time),
packs the sales rows into the dashboard template and writes:
    index.html
    data/sales_2025.csv
    data/products.csv
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import generate_dataset as g  # noqa: E402

CATS = ["Interior Emulsion", "Exterior Emulsion", "Primer", "Enamel", "Putty",
        "Distemper", "Waterproofing", "Tile Care", "Hardware"]
CTYPES = ["Walk-in", "Painter", "Contractor"]
PAYS = ["UPI", "Cash", "Card"]

pidx = {p["Product_ID"]: i for i, p in enumerate(g.products)}
products = [[p["Product_Name"], p["Category"], p["Sub_Category"], p["Tier"], p["Pack_Label"],
             p["Pack_Size"], p["Unit"], p["Selling_Price"], p["Margin_Pct"]] for p in g.products]

rows, bill_ids = [], {}
for r in g.rows:
    b = bill_ids.setdefault(r["Bill_No"], len(bill_ids))
    rows.append([r["Bill_Date"].timetuple().tm_yday - 1, b, CTYPES.index(r["Customer_Type"]),
                 PAYS.index(r["Payment_Mode"]), pidx[r["Product_ID"]], r["Quantity"]])

data = {"year": 2025, "cats": CATS, "ctypes": CTYPES, "pays": PAYS, "products": products, "rows": rows}
tpl = open(os.path.join(HERE, "dashboard_template.html"), encoding="utf-8").read()
html = tpl.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
sales_cols = ["Bill_No", "Bill_Date", "Month_No", "Month", "Day_Name", "Customer_Type", "Payment_Mode",
              "Line_No", "Product_ID", "Brand", "Category", "Sub_Category", "Tier", "Product_Name",
              "Pack_Size", "Quantity", "Unit_Price", "Line_Amount", "Margin_Pct", "Margin_Amount"]
with open(os.path.join(ROOT, "data", "sales_2025.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=sales_cols)
    w.writeheader()
    for r in g.rows:
        w.writerow({**r, "Bill_Date": r["Bill_Date"].isoformat()})
prod_cols = ["Product_ID", "Brand", "Category", "Sub_Category", "Tier", "Product_Name", "Pack_Size",
             "Unit", "Pack_Label", "MRP", "Selling_Price", "Margin_Pct", "Price_Source"]
with open(os.path.join(ROOT, "data", "products.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=prod_cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(g.products)

print(f"index.html written: {len(rows)} sales lines, {len(bill_ids)} bills, {len(products)} products")
