# Building the dashboard in Tableau Public

These steps rebuild the same dashboard in Tableau Public (free). It takes about 1–1.5 hours the first time.

## 1. Connect the data

1. Install Tableau Public from https://public.tableau.com and sign in.
2. **Connect → Microsoft Excel →** `data/Padmavathi_Hardware_Sales_2025.xlsx`.
3. Drag the **Sales** sheet onto the canvas. (It already has product, category and price columns, so no join is needed.)
4. Check the data types: `Bill_Date` = Date, `Quantity`, `Unit_Price`, `Line_Amount`, `Margin_Amount` = Number.

## 2. Calculated fields

Create these with **Analysis → Create Calculated Field**:

| Name | Formula |
|---|---|
| Total Sales | `SUM([Line_Amount])` |
| Total Margin | `SUM([Margin_Amount])` |
| Bills | `COUNTD([Bill_No])` |
| Average Bill | `SUM([Line_Amount]) / COUNTD([Bill_No])` |
| Margin % | `SUM([Margin_Amount]) / SUM([Line_Amount])` |
| Litres Sold | `IF [Category] = "Interior Emulsion" THEN [Quantity] * FLOAT(SPLIT([Pack_Size], " ", 1)) END` |
| Price per Litre | `SUM(IF [Category] = "Interior Emulsion" THEN [Line_Amount] END) / SUM([Litres Sold])` |
| Festival | `CASE MONTH([Bill_Date]) WHEN 3 THEN "Ugadi" WHEN 9 THEN "Navratri" WHEN 10 THEN "Diwali" ELSE "" END` |
| Day Number | `DATEPART('weekday', [Bill_Date])` |
| Open Days | `COUNTD([Bill_Date])` |
| Avg Sales per Open Day | `SUM([Line_Amount]) / COUNTD([Bill_Date])` |
| Category Month Share | `SUM([Line_Amount]) / WINDOW_MAX(SUM([Line_Amount]))` (Compute Using: Bill_Date month, for the heatmap) |

Format Total Sales, Total Margin and Average Bill as currency: **₹, 0 decimals**. Format Margin % as a percentage with 1 decimal.

## 3. Worksheets

| Sheet | Columns | Rows | Marks | Notes |
|---|---|---|---|---|
| KPI – Sales | – | – | Text: Total Sales | Make one sheet each for Bills, Average Bill, Total Margin, Margin % |
| Sales by Month | MONTH(Bill_Date) (discrete) | Total Sales | Bar | Add Festival to Label or put it under the axis |
| Sales by Category | Total Sales | Category | Bar | Sort descending; show labels |
| Customer Type | Total Sales | Customer_Type | Bar | Tooltip: Bills, Average Bill |
| Payment Mode | Total Sales | – | Bar (stacked) | Payment_Mode on Colour; Quick Table Calc → Percent of Total |
| Day of Week | WEEKDAY(Bill_Date) | Avg Sales per Open Day | Bar | Sort Mon → Sun |
| Top 10 Products | Total Sales | Product_Name | Bar | Filter Product_Name → Top 10 by Total Sales |
| Emulsion Litres | Litres Sold | Product_Name | Bar | Filter Category = Interior Emulsion |
| Emulsion Value | Total Sales | Product_Name | Bar | Same filter; put next to Emulsion Litres |
| Seasonality | MONTH(Bill_Date) | Category | Square | Colour: Category Month Share (blue, sequential) |

Use one colour (blue) for single-series bars. Only the Payment Mode sheet needs three colours.

## 4. Dashboard

1. **New Dashboard**, size **Automatic** (or 1200 × 1400).
2. Top row: the five KPI sheets.
3. Row 2: Sales by Month (wide) and Sales by Category.
4. Row 3: Customer Type, Payment Mode, Day of Week.
5. Row 4: Top 10 Products, then Emulsion Litres and Emulsion Value side by side.
6. Row 5: Seasonality heatmap (full width).
7. Add filters for **Month of Bill_Date** (range), **Category**, **Customer_Type** and **Payment_Mode**.
   For each filter: **Apply to Worksheets → All Using This Data Source**.
8. Add a text box at the bottom: "Bills simulated from an owner questionnaire; see GitHub for the method."

## 5. Publish

1. **File → Save to Tableau Public As…** and name it *Padmavathi Hardware Sales Dashboard 2025*.
2. Copy the link and add it to the README under "Live dashboard" and to your resume.
