# Padmavathi Hardware – Sales Dashboard (2025)

A sales dashboard for my family's paint and hardware shop, **Padmavathi Hardware** in Koramangala, Bengaluru.
The shop is an Asian Paints dealer. It also sells waterproofing products (Dr. Fixit, Roff), tile products and hardware.

**Live dashboard:** https://tushaalgadiya-hue.github.io/padmavathi-hardware-sales-dashboard/

![Dashboard screenshot](dashboard_screenshot.png)

## Why I did this

This was a personal project, not part of a job or a course. I did it in my free time while I was learning Tableau.
I wanted to use what I was learning on something real and useful, and my father's shop was the obvious choice.
I looked at how the shop sells across the year, which products and customers matter most, and when sales go up
and down. Then I talked through what I found with my father. It helped both of us understand our own business better.

I first built the dashboard in Tableau. This repository has a web version, so anyone can open it in a browser
without installing anything.

## What the dashboard shows

- Total sales, number of bills, average bill and margin for any month range
- Sales by month, with festival months marked (Ugadi, Navratri, Diwali)
- Sales by category, customer type and payment mode
- Average sales on each day of the week
- Top 10 products
- Interior emulsions: litres sold compared with sales value
- A seasonality heatmap showing which months matter most for each category

Every chart responds to the filters at the top (month range, category, customer type, payment mode).
Each chart also has a **Table** button that shows the numbers behind it.

## Main findings

- The shop does about **₹80 lakh** a year from about **19,500 bills**. The average bill is about **₹410**.
- **October** is the best month (about ₹8.8 lakh) because of Navratri, Dasara and Diwali. **June and July** are the slowest because of the monsoon.
- **Hardware** (about ₹22 lakh) and **interior emulsions** (about ₹22 lakh) are the two biggest categories.
- **Walk-in customers** bring in about half the sales, more than painters or contractors.
- About **70%** of sales are paid by **UPI**. Card payments are very rare.
- **Saturday** is the busiest day. Sunday is the quietest.
- **Tractor Emulsion** sells the most litres. But Premium and Royale earn more per litre, so Apcolite Premium brings in slightly more money.
- Waterproofing sells best from February to May, before the rains. Exterior paint drops sharply in June and July.

## What this means for the shop

- **Stock up before October.** Navratri, Dasara and Diwali bring the biggest month of the year. Paint, primer and putty should be in stock by early September.
- **Order waterproofing before the rains.** Dr. Fixit and Roff sell best from February to May, so stock should be ready by February.
- **Keep June and July light.** These are the slowest months, especially for exterior paint, so this is the time to clear old stock rather than order more.
- **Saturday needs the most hands.** It is the busiest day of the week. Sunday is the quietest.
- **Suggest the next paint up.** Tractor sells the most litres, but Premium and Royale bring in more money per litre. Showing walk-in customers the next level up can raise the bill without extra footfall.
- **Hardware keeps customers coming.** It brings in almost as much as interior paint, from many small bills. Keeping popular items like tower bolts, hinges and curtain brackets always in stock matters.

## How the data was made

The shop does not keep digital sales records, so I built the dataset in three steps:

1. **Owner questionnaire.** I asked my father about the product range, pack sizes, prices, types of customers,
   payment modes, busy months, daily bill count, margins and yearly sales. His answers are in the
   `Owner_Questionnaire` sheet of the Excel file.
2. **Prices.** I used my father's prices where he gave them (for example Tractor Emulsion, brushes, putty blades,
   thinners, POP). For the rest I used published MRPs from the Asian Paints website and other online listings.
   The `Price_Source` column says where each price came from.
3. **Simulated bills.** I wrote a Python script (`generate_dataset.py`) that creates bill-by-bill sales
   for 2025 from the questionnaire answers: the customer mix, payment mix, seasonal pattern and yearly total.
   It uses a fixed random seed, so it gives the same data every time.

So the dataset shows the shop's real pattern and scale, but the individual bills are **simulated**.
They are not copied from the shop's billing records.

## Files

| File | What it is |
|---|---|
| `index.html` | The dashboard. Opens in any browser, no install needed |
| `Padmavathi_Hardware_Sales_2025.xlsx` | Full dataset: owner questionnaire, assumptions, products, sales, summary |
| `sales_2025.csv` | One row per bill line (25,736 rows) |
| `products.csv` | Product list with prices and margins (136 products) |
| `generate_dataset.py` | Creates the 2025 bills from the owner's answers |
| `build_workbook.py` | Writes the Excel file |
| `build_dashboard.py` | Writes `index.html` and the CSV files |
| `dashboard_template.html` | Dashboard layout and chart code |
| `dashboard_screenshot.png` | Screenshot used in this README |
| `tableau_guide.md` | Steps to build the same dashboard in Tableau Public |
| `requirements.txt` | Python package needed (openpyxl) |

## How to rebuild everything

```bash
pip install -r requirements.txt
python build_workbook.py Padmavathi_Hardware_Sales_2025.xlsx
python build_dashboard.py
```

To change an assumption (for example the busy months or the customer mix), edit the numbers in the
`ASSUMPTIONS` section of `generate_dataset.py` and run the two commands again.

## Tools used

- **Python** (openpyxl, csv) for the dataset and Excel file
- **HTML, CSS and JavaScript** (no libraries) for the dashboard
- **Excel** for checking the data (the `Summary` sheet uses live formulas)
- **Tableau Public** version: see `tableau_guide.md`

## Author

Tushaal Gadiya, B.Sc. Data Science, Christ University, Bengaluru
