import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
import generate_dataset as g

OUT = sys.argv[1] if len(sys.argv) > 1 else "Padmavathi_Hardware_Sales_2025.xlsx"
F = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
TITLE = Font(name=F, size=14, bold=True, color="1F3864")
BLUE = Font(name=F, size=10, color="0000FF")
YELLOW = PatternFill("solid", fgColor="FFFF00")
PENDING = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
INR = '"₹"#,##0'
INR2 = '"₹"#,##0.00'

wb = Workbook()


def header(ws, row, cols, widths=None):
    for i, c in enumerate(cols, start=1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font, cell.fill, cell.border = HDR_FONT, HDR_FILL, BOX
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    if widths:
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w


# ---------------------------------------------------------------- About
ws = wb.active
ws.title = "About"
ws.column_dimensions["A"].width = 24
ws.column_dimensions["B"].width = 100
ws["A1"] = "Padmavathi Hardware, Koramangala: Paint & Hardware Sales Dataset (Jan–Dec 2025)"
ws["A1"].font = TITLE
info = [
    ("Business", "Padmavathi Hardware, Koramangala, Bengaluru. Family-run Asian Paints dealer that also sells waterproofing (Dr. Fixit, Roff), tile products and hardware. Yearly sales about ₹80 lakh (owner)."),
    ("Purpose", "Dataset for a Tableau sales dashboard: sales by product, category, month, customer type and payment mode."),
    ("How it was built", "1) Owner questionnaire (sheet Owner_Questionnaire): product range, pack sizes, customer types, payment modes, busy months, bills per day and margins.\n"
                         "2) Prices: the owner's quoted prices where he gave them; otherwise Asian Paints' published MRP times the store's usual discount (sheet Products, column Price_Source).\n"
                         "3) Bill-level rows (sheet Sales) were simulated in Python from the owner's answers (sheet Assumptions), using a fixed random seed so the file can be regenerated exactly. They are not copied from the shop's billing records."),
    ("Sheets", "Owner_Questionnaire: questions asked and answers.\nAssumptions: the owner's answers turned into numbers used by the simulation.\nProducts: product master (136 SKUs).\n"
               "Sales: one row per bill line (main table for Tableau).\nSummary: quick checks using live formulas on the Sales sheet."),
    ("Period / days", "1 Jan 2025 to 31 Dec 2025. Open Monday to Sunday; closed on one Sunday a month (owner: closed only when the family goes out)."),
    ("Colour legend", "Yellow cells = assumptions to confirm with the owner. Peach rows in Owner_Questionnaire = answer still pending. Blue text = typed-in inputs."),
    ("Tableau tip", "Connect to this file, drag the Sales sheet in. Bill_Date is a real date field. Use Line_Amount for sales, Margin_Amount for profit and COUNTD(Bill_No) for number of bills."),
]
for i, (k, v) in enumerate(info, start=3):
    ws.cell(row=i, column=1, value=k).font = BOLD
    c = ws.cell(row=i, column=2, value=v)
    c.font, c.alignment = BODY, WRAP
    ws.cell(row=i, column=1).alignment = WRAP

r = len(info) + 5
ws.cell(row=r, column=1, value="Sales sheet columns").font = TITLE
r += 1
header(ws, r, ["Column", "Meaning"])
cols = [
    ("Bill_No", "Bill number (PH25-000001 ...). One bill can have several lines."),
    ("Bill_Date", "Date of the bill."),
    ("Month_No / Month", "Month number (1-12) and short name (Jan-Dec)."),
    ("Day_Name", "Day of week."),
    ("Customer_Type", "Walk-in, Painter or Contractor."),
    ("Payment_Mode", "UPI, Cash or Card (no credit given by the shop)."),
    ("Line_No", "Line number within the bill."),
    ("Product_ID", "Links to the Products sheet."),
    ("Brand / Category / Sub_Category / Tier", "Product grouping. Tier (Economy / Premium / Luxury) applies to emulsions only."),
    ("Product_Name / Pack_Size", "Product and pack (e.g. 4 L, 20 kg)."),
    ("Quantity", "Number of packs sold on that line."),
    ("Unit_Price", "Selling price per pack (₹)."),
    ("Line_Amount", "Quantity x Unit_Price (₹)."),
    ("Margin_Pct / Margin_Amount", "Owner's margin on that product and the resulting profit (₹)."),
]
for i, (k, v) in enumerate(cols, start=r + 1):
    ws.cell(row=i, column=1, value=k).font = BOLD
    ws.cell(row=i, column=2, value=v).font = BODY
    for c in (1, 2):
        ws.cell(row=i, column=c).border = BOX

# ---------------------------------------------------------------- Questionnaire
wq = wb.create_sheet("Owner_Questionnaire")
wq["A1"] = "Owner questionnaire: Padmavathi Hardware"
wq["A1"].font = TITLE
wq["A2"] = "Answers given by the owner. Peach rows still need an answer."
wq["A2"].font = Font(name=F, size=10, italic=True)
header(wq, 4, ["No.", "Section", "Question", "Owner's answer", "Used in dataset as"], [5, 16, 48, 60, 42])
Q = [
    ("Products", "Which brands of paint do you sell?", "Asian Paints.", "Brand column"),
    ("Products", "What are the main paint categories?", "Interior and exterior emulsions, interior and exterior primers, enamels, putty, distemper, waterproofing. Hardware also sold.", "Category column"),
    ("Products", "Which interior emulsions do you stock, from lowest to highest quality?", "Tractor Emulsion (lowest), Premium Emulsion, Royale Luxury Emulsion, Royale Matt, Royale Shyne.", "Interior Emulsion products + Tier"),
    ("Products", "Which exterior emulsions do you stock?", "Ace, Apex, Apex Ultima, Apex Shyne, Apex Damp Proof and others.", "Exterior Emulsion products (Damp Proof listed as SmartCare Damp Proof)"),
    ("Products", "Which waterproofing products do you sell?", "Dr. Fixit, Roff and many others.", "Dr. Fixit LW+, Raincoat, URP"),
    ("Pack sizes", "Pack sizes for emulsions and primers?", "1 L, 4 L, 10 L, 20 L.", "Products: Pack_Size"),
    ("Pack sizes", "Pack sizes for enamels?", "1 L and 4 L only.", "Products: Pack_Size"),
    ("Pack sizes", "Pack sizes for putty?", "Bags: 5, 10, 20, 30 kg. Acrylic putty buckets: 1, 5, 10, 20 kg.", "Products: Pack_Size"),
    ("Pack sizes", "Pack sizes for distemper?", "1 kg, 10 kg, 20 kg.", "Products: Pack_Size"),
    ("Prices", "Selling price of Tractor Emulsion?", "1 L ₹220, 4 L ₹780, 10 L ₹1,800, 20 L about ₹2,600–2,700.", "Products: Selling_Price (used ₹2,650 for 20 L)"),
    ("Prices", "Selling price of Premium Emulsion?", "1 L ₹380, 4 L about ₹850, 10 L not sure.", "1 L used as given. 4 L ₹850 looked low next to the 1 L price, so 4 L/10 L/20 L use MRP x discount. CONFIRM."),
    ("Prices", "Prices of other products?", "Not sure. Use Asian Paints website / general selling prices.", "MRP x store discount (see Assumptions)"),
    ("Customers", "Who buys from the shop?", "Painters, contractors (sometimes) and walk-in customers.", "Customer_Type column"),
    ("Customers", "Who brings in the most sales by value?", "Walk-in customers.", "Customer mix in Assumptions"),
    ("Payments", "How do customers pay? Do you give credit?", "No credit. Mostly UPI, sometimes cash. Card is very rare (1–2 customers).", "Payment_Mode column"),
    ("Volume", "Roughly how many bills on a normal day?", "About 70.", "Bills per day in Assumptions"),
    ("Volume", "Which months are busiest?", "Sep–Nov (Navratri, Dasara, Diwali) and Jan–Mar.", "Monthly and festival factors in Assumptions"),
    ("Margin", "What margin do you make?", "Paints about 3–4%, hardware about 2–3%, waterproofing about 3–4%.", "Margin_Pct column"),
    ("Days", "Is the shop open on Sundays?", "Mostly yes. Closed only if the family has gone out.", "Open Sundays (slower day); 1 Sunday a month closed"),
    ("Products", "Which interior emulsion sells the most?", "Tractor Emulsion sells the most.", "Tractor given the biggest share of emulsion sales"),
    ("Products", "Which hardware items sell the most?", "Tower bolts, curtain brackets, curtain rods, door handles, hinges of all sizes, door locks (Godrej). Many more items too.", "Hardware products and pick weights"),
    ("Products", "Which Roff products do you sell?", "Roff waterproofing cement, Roff grout, Roff liquid, Roff acid tile cleaner and more.", "Roff products under Waterproofing and Tile Care"),
    ("Margin", "Is the 3–4% margin on paint correct?", "Yes.", "Margin_Pct column"),
    ("Volume", "What are the shop's yearly sales?", "About ₹80 lakh.", "Bills per day set so the year totals about ₹80 lakh"),
    ("Prices", "Prices of painting tools?", "Brush 1\" ₹25–30, 2\" ₹50, 3\" ₹75, 4\" ₹100 (better 4\" ₹200). Putty blade 1\" ₹10, 2\" ₹15, 3\" ₹20, 4\" ₹30, 6\" ₹35, 8\" ₹40. Sandpaper red ₹10, black ₹20 a sheet. Masking tape ₹45. Cleaning cloth ₹50.", "Products: Selling_Price (1\" brush ₹30)"),
    ("Prices", "Prices of thinners?", "Enamel thinner 0.5 L ₹70, 1 L ₹130. NC thinner 0.5 L ₹130, 1 L ₹250.", "Products: Selling_Price"),
    ("Prices", "Prices of M-Seal, putty, cement, POP?", "M-Seal ₹10, white ₹20, big ₹30. Birla putty 1 kg ₹50. White cement 1 kg ₹45. POP 1 kg ₹30, 3 kg ₹90. Fevicol SH at MRP.", "Products: Selling_Price"),
    ("Prices", "Hinges, handles, tower bolts and locks?", "Hinges and handles in brass and aluminium (brass costlier). Tower bolts in powder coated, aluminium and brass (powder coated cheapest). Godrej padlocks 20, 50, 75, 125 mm and door locks, sold at MRP.", "Separate products per material and size; prices from websites"),
]
for i, (sec, q, a, u) in enumerate(Q, start=5):
    vals = [i - 4, sec, q, a, u]
    for j, v in enumerate(vals, start=1):
        c = wq.cell(row=i, column=j, value=v)
        c.font, c.alignment, c.border = BODY, WRAP, BOX
        if sec == "Pending":
            c.fill = PENDING
wq.freeze_panes = "A5"

# ---------------------------------------------------------------- Assumptions
wa = wb.create_sheet("Assumptions")
wa["A1"] = "Assumptions used to simulate bills (from owner's answers)"
wa["A1"].font = TITLE
wa["A2"] = ("Yellow = confirm with owner. These values drove the Python simulation; changing them here does not "
            "regenerate the Sales sheet (rerun generate_dataset.py with new values).")
wa["A2"].font = Font(name=F, size=10, italic=True)
wa.column_dimensions["A"].width = 34
wa.column_dimensions["B"].width = 14
wa.column_dimensions["C"].width = 70
row = 4


def sec(title):
    global row
    wa.cell(row=row, column=1, value=title).font = BOLD
    row += 1
    header(wa, row, ["Item", "Value", "Source / note"])
    row += 1


def put(item, val, note, fmt=None, confirm=False):
    global row
    a = wa.cell(row=row, column=1, value=item)
    b = wa.cell(row=row, column=2, value=val)
    c = wa.cell(row=row, column=3, value=note)
    a.font, c.font = BODY, BODY
    b.font = BLUE
    if fmt:
        b.number_format = fmt
    if confirm:
        b.fill = YELLOW
    for x in (a, b, c):
        x.border = BOX
    c.alignment = WRAP
    row += 1


sec("Volume")
put("Yearly sales target (₹)", g.TARGET_YEARLY_SALES, "Owner: about ₹80 lakh a year", INR)
put("Bills on an average day", g.BASE_BILLS_PER_DAY,
    "Owner said about 70. At 70 bills the year came to about ₹1 crore, so 55 is used to match ₹80 lakh. Busy days still go above 70.",
    confirm=True)
put("Days open", "All 7 days", "Owner: open most Sundays")
put("Sundays closed per month", g.SUNDAYS_CLOSED_PER_MONTH, "Owner: closed only when the family goes out", confirm=True)
put("Random seed", g.SEED, "Fixed so the dataset can be regenerated exactly")
row += 1
sec("Month factor (x normal day)")
for m, f in g.MONTH_FACTOR.items():
    note = {10: "Peak: Navratri / Dasara / Diwali", 9: "Navratri starts", 11: "After Diwali, still busy",
            1: "Busy: Jan–Mar (owner)", 2: "Busy: Jan–Mar (owner)", 3: "Busy: Jan–Mar, pre-Ugadi",
            6: "Monsoon, slow", 7: "Monsoon, slowest", 8: "Monsoon"}.get(m, "")
    put(__import__("calendar").month_name[m], f, note, "0.00", confirm=True)
row += 1
sec("Festival uplift (on top of month factor)")
for s, e, up, lab in g.FESTIVAL_WINDOWS:
    put(lab, up, f"{s:%d %b} to {e:%d %b %Y}", "0.00")
row += 1
sec("Day-of-week factor")
for k, f in g.DOW_FACTOR.items():
    put(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][k], f,
        "Saturday busiest, Sunday slower", "0.00", confirm=True)
row += 1
sec("Customer mix (share of bills)")
for k, v in g.CUSTOMER_MIX.items():
    put(k, v, "Owner: walk-ins bring the most sales by value; contractors buy sometimes", "0%", confirm=True)
row += 1
sec("Payment mix (share of bills)")
for ct, d in g.PAYMENT_MIX.items():
    for k, v in d.items():
        put(f"{ct} – {k}", v, "Owner: mostly UPI, sometimes cash, card very rare; no credit", "0%", confirm=True)
row += 1
sec("Prices and margins")
put("Paint store price vs MRP", g.PAINT_DISCOUNT, "Based on owner's Tractor 1 L (₹220 vs MRP ₹258) and 4 L (₹780 vs ₹953)", "0%")
put("Waterproofing price vs MRP", g.WP_DISCOUNT, "Assumed", "0%", confirm=True)
put("Hardware price vs typical retail", g.HW_DISCOUNT, "Owner's own prices used where given; Godrej sold at MRP", "0%")
put("Paint, waterproofing & Roff margin", "3% – 4%", "Owner (each product given a fixed value in this range)")
put("Hardware margin", "2% – 3%", "Owner (each product given a fixed value in this range)")
row += 1
sec("Seasonal shift by job type (x normal share)")
for b, d in g.SEASON_ADJ.items():
    for m, f in d.items():
        put(f"{b} – {__import__('calendar').month_abbr[m]}", f,
            "Waterproofing bought before the monsoon" if b == "Waterproofing" else "Little exterior work in the monsoon",
            "0.00", confirm=True)
row += 1
sec("Price sources")
put("Asian Paints MRP", "asianpaints.com", "Product pages, MRP inclusive of taxes (checked Dec 2026)")
put("Roff prices", "Flipkart / IndiaMART / TradeIndia", "Online retail listings; confirm with owner")
put("Godrej lock MRPs", "Moglix / McCoy Mart", "20 mm, 50 mm padlocks and mortise locks; 75 mm and 125 mm estimated")
put("Other published prices", "aapkapainter.com / nobroker.in", "Used where asianpaints.com did not show the MRP")

# ---------------------------------------------------------------- Products
wp = wb.create_sheet("Products")
pcols = ["Product_ID", "Brand", "Category", "Sub_Category", "Tier", "Product_Name", "Pack_Size", "Unit",
         "Pack_Label", "MRP", "Selling_Price", "Discount_vs_MRP", "Margin_Pct", "Price_Source"]
header(wp, 1, pcols, [11, 13, 18, 22, 10, 34, 10, 6, 11, 11, 12, 12, 11, 58])
for i, p in enumerate(g.products, start=2):
    for j, k in enumerate(pcols, start=1):
        if k == "Discount_vs_MRP":
            c = wp.cell(row=i, column=j, value=f"=IFERROR(1-K{i}/J{i},0)")
            c.number_format = "0.0%"
        else:
            c = wp.cell(row=i, column=j, value=p[k])
        c.font, c.border = BODY, BOX
    wp.cell(row=i, column=10).number_format = INR
    wp.cell(row=i, column=11).number_format = INR
    wp.cell(row=i, column=13).number_format = "0.0%"
    if p["Price_Source"].startswith(("Estimated", "Typical")):
        wp.cell(row=i, column=11).fill = YELLOW
wp.freeze_panes = "A2"
wp.auto_filter.ref = f"A1:{get_column_letter(len(pcols))}{len(g.products) + 1}"
n = len(g.products) + 3
wp.cell(row=n, column=1, value="Yellow price = estimated (no published MRP found for that pack, or a typical hardware price). Confirm with owner.").font = Font(name=F, size=9, italic=True)

# ---------------------------------------------------------------- Sales
wsales = wb.create_sheet("Sales")
scols = ["Bill_No", "Bill_Date", "Month_No", "Month", "Day_Name", "Customer_Type", "Payment_Mode", "Line_No",
         "Product_ID", "Brand", "Category", "Sub_Category", "Tier", "Product_Name", "Pack_Size", "Quantity",
         "Unit_Price", "Line_Amount", "Margin_Pct", "Margin_Amount"]
header(wsales, 1, scols, [14, 11, 9, 7, 9, 13, 12, 7, 10, 12, 17, 21, 9, 33, 9, 8, 10, 12, 10, 13])
for i, rw in enumerate(g.rows, start=2):
    for j, k in enumerate(scols, start=1):
        c = wsales.cell(row=i, column=j, value=rw[k])
        c.font = BODY
    wsales.cell(row=i, column=2).number_format = "DD-MM-YYYY"
    wsales.cell(row=i, column=17).number_format = INR
    wsales.cell(row=i, column=18).number_format = INR
    wsales.cell(row=i, column=19).number_format = "0.0%"
    wsales.cell(row=i, column=20).number_format = INR2
wsales.freeze_panes = "A2"
N = len(g.rows) + 1
wsales.auto_filter.ref = f"A1:T{N}"

# ---------------------------------------------------------------- Summary
wsum = wb.create_sheet("Summary")
wsum["A1"] = "Summary (live formulas on the Sales sheet)"
wsum["A1"].font = TITLE
for col, w in zip("ABCDEFGH", [20, 12, 16, 14, 14, 3, 20, 16]):
    wsum.column_dimensions[col].width = w
R = f"Sales!$R$2:$R${N}"
T = f"Sales!$T$2:$T${N}"
H = f"Sales!$H$2:$H${N}"


def rng_(col):
    return f"Sales!${col}$2:${col}${N}"


# Headline KPIs
wsum["A3"], wsum["B3"] = "Total sales (₹)", f"=SUM({R})"
wsum["A4"], wsum["B4"] = "Total margin (₹)", f"=SUM({T})"
wsum["A5"], wsum["B5"] = "Number of bills", f"=COUNTIF({H},1)"
wsum["A6"], wsum["B6"] = "Average bill (₹)", "=IFERROR(B3/B5,0)"
wsum["A7"], wsum["B7"] = "Margin %", "=IFERROR(B4/B3,0)"
for rr, fmt in zip(range(3, 8), [INR, INR, "#,##0", INR, "0.0%"]):
    wsum[f"A{rr}"].font = BOLD
    wsum[f"B{rr}"].font = BODY
    wsum[f"B{rr}"].number_format = fmt

# Monthly table
r0 = 9
header_cells = ["Month", "Bills", "Sales (₹)", "Margin (₹)", "Avg bill (₹)"]
for j, h in enumerate(header_cells, start=1):
    c = wsum.cell(row=r0, column=j, value=h)
    c.font, c.fill, c.border = HDR_FONT, HDR_FILL, BOX
for m in range(1, 13):
    rr = r0 + m
    wsum.cell(row=rr, column=1, value=__import__("calendar").month_abbr[m])
    wsum.cell(row=rr, column=2, value=f"=COUNTIFS({rng_('C')},{m},{H},1)")
    wsum.cell(row=rr, column=3, value=f"=SUMIFS({R},{rng_('C')},{m})")
    wsum.cell(row=rr, column=4, value=f"=SUMIFS({T},{rng_('C')},{m})")
    wsum.cell(row=rr, column=5, value=f"=IFERROR(C{rr}/B{rr},0)")
rt = r0 + 13
wsum.cell(row=rt, column=1, value="Total")
wsum.cell(row=rt, column=2, value=f"=SUM(B{r0+1}:B{r0+12})")
wsum.cell(row=rt, column=3, value=f"=SUM(C{r0+1}:C{r0+12})")
wsum.cell(row=rt, column=4, value=f"=SUM(D{r0+1}:D{r0+12})")
wsum.cell(row=rt, column=5, value=f"=IFERROR(C{rt}/B{rt},0)")
for rr in range(r0 + 1, rt + 1):
    for j, fmt in zip(range(1, 6), [None, "#,##0", INR, INR, INR]):
        c = wsum.cell(row=rr, column=j)
        c.font = BOLD if rr == rt else BODY
        c.border = BOX
        if fmt:
            c.number_format = fmt


def side_table(start_row, title, col_letter, keys):
    hdr = [title, "Sales (₹)"]
    for j, h in enumerate(hdr):
        c = wsum.cell(row=start_row, column=7 + j, value=h)
        c.font, c.fill, c.border = HDR_FONT, HDR_FILL, BOX
    for i, k in enumerate(keys, start=1):
        a = wsum.cell(row=start_row + i, column=7, value=k)
        b = wsum.cell(row=start_row + i, column=8,
                      value=f"=SUMIFS({R},{rng_(col_letter)},G{start_row + i})")
        a.font, b.font, a.border, b.border = BODY, BODY, BOX, BOX
        b.number_format = INR
    return start_row + len(keys) + 2


nr = side_table(3, "Category", "K", ["Interior Emulsion", "Exterior Emulsion", "Primer", "Enamel", "Putty",
                                     "Distemper", "Waterproofing", "Tile Care", "Hardware"])
nr = side_table(nr, "Customer type", "F", ["Walk-in", "Painter", "Contractor"])
nr = side_table(nr, "Payment mode", "G", ["UPI", "Cash", "Card"])
nr = side_table(nr, "Emulsion tier", "M", ["Economy", "Premium", "Luxury"])

# order sheets: About, Questionnaire, Assumptions, Products, Sales, Summary
wb.save(OUT)
print("saved", OUT, "rows", N - 1)
