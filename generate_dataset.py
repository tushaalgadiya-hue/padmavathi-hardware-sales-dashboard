"""
Padmavathi Hardware (Koramangala) - 2025 paint & hardware sales dataset.

Product list, pack sizes, customer types, payment modes, busy months, daily bill
volume and margins come from the owner's questionnaire answers. Prices are the
owner's quoted prices where given, otherwise Asian Paints published MRP x store
discount. Individual bills are simulated from these answers with a fixed seed,
so the file is reproducible.
"""
import random
import datetime as dt
import math

SEED = 2025
rng = random.Random(SEED)

# ----------------------------------------------------------------------------
# PRODUCT CATALOGUE
# (product, category, sub_category, tier, brand, unit, {pack: mrp}, price_source)
# ----------------------------------------------------------------------------
PAINT_DISCOUNT = 0.83      # store price vs MRP, calibrated on owner's Tractor 1L/4L prices
WP_DISCOUNT = 0.85         # Dr. Fixit / waterproofing
HW_DISCOUNT = 1.00         # hardware sold at typical retail price

AP = "Asian Paints"
SRC_AP = "Asian Paints MRP (asianpaints.com) x store discount"
SRC_WEB = "Published retail price (aapkapainter.com / nobroker.in) x store discount"
SRC_EST = "Estimated: scaled from another pack size of same product"
SRC_HW = "Typical Bengaluru retail price (to confirm with owner)"

catalogue = [
    # Interior emulsions
    ("Tractor Emulsion", "Interior Emulsion", "Economy", 1, AP, "L",
     {1: 258, 4: 953, 10: 2230, 20: 4180}, SRC_AP),
    ("Apcolite Premium Emulsion", "Interior Emulsion", "Premium", 2, AP, "L",
     {1: 489, 4: 1885, 10: 4550, 20: 8750}, SRC_AP),
    ("Royale Luxury Emulsion", "Interior Emulsion", "Luxury", 3, AP, "L",
     {1: 810, 4: 3170, 10: 7750, 20: 15210}, SRC_AP),
    ("Royale Matt", "Interior Emulsion", "Luxury", 3, AP, "L",
     {1: 889, 4: 3480, 10: 8530, 20: 16730}, SRC_WEB),
    ("Royale Shyne", "Interior Emulsion", "Luxury", 3, AP, "L",
     {1: 471, 4: 1843, 10: 4562, 20: 8996}, SRC_WEB),
    # Exterior emulsions
    ("Ace Exterior Emulsion", "Exterior Emulsion", "Economy", 1, AP, "L",
     {1: 301, 4: 1170, 10: 2560, 20: 5030}, SRC_WEB),
    ("Apex Weatherproof Emulsion", "Exterior Emulsion", "Premium", 2, AP, "L",
     {1: 494, 4: 1895, 10: 4650, 20: 8510}, SRC_WEB),
    ("Apex Shyne", "Exterior Emulsion", "Premium", 2, AP, "L",
     {1: 560, 4: 2150, 10: 5250, 20: 10200}, SRC_EST),
    ("Apex Ultima", "Exterior Emulsion", "Luxury", 3, AP, "L",
     {1: 700, 4: 2735, 10: 6590, 20: 12710}, SRC_AP),
    ("SmartCare Damp Proof", "Exterior Emulsion", "Damp Proof", 3, AP, "L",
     {1: 468, 4: 1790, 10: 4250, 20: 7798}, SRC_WEB),
    # Primers
    ("TruCare Interior Wall Primer (WT)", "Primer", "Interior Primer", 1, AP, "L",
     {1: 140, 4: 500, 10: 1120, 20: 2104}, SRC_WEB),
    ("TruCare Exterior Wall Primer", "Primer", "Exterior Primer", 1, AP, "L",
     {1: 170, 4: 610, 10: 1360, 20: 2574}, SRC_WEB),
    # Enamels
    ("Apcolite Premium Gloss Enamel", "Enamel", "Gloss Enamel", 2, AP, "L",
     {1: 412, 4: 1590}, SRC_AP),
    ("Apcolite Premium Satin Enamel", "Enamel", "Satin Enamel", 2, AP, "L",
     {1: 497, 4: 1920}, SRC_AP),
    # Putty
    ("TruCare Wall Putty (Bag)", "Putty", "Wall Putty Bag", 1, AP, "kg",
     {5: 230, 10: 440, 20: 840, 30: 1200}, SRC_EST),
    ("Acrylic Wall Putty (Bucket)", "Putty", "Acrylic Putty", 2, AP, "kg",
     {1: 110, 5: 460, 10: 880, 20: 1450}, SRC_EST),
    # Distemper
    ("Tractor Uno Acrylic Distemper", "Distemper", "Acrylic Distemper", 1, AP, "kg",
     {1: 95, 10: 820, 20: 1580}, SRC_WEB),
    ("Tractor Synthetic Distemper", "Distemper", "Synthetic Distemper", 1, AP, "kg",
     {1: 82, 10: 700, 20: 1344}, SRC_WEB),
    # Waterproofing
    ("Dr. Fixit Pidiproof LW+", "Waterproofing", "Integral Waterproofing", 2, "Dr. Fixit", "L",
     {1: 260, 5: 1100, 20: 4200}, SRC_EST),
    ("Dr. Fixit Raincoat Classic", "Waterproofing", "Wall Coating", 2, "Dr. Fixit", "L",
     {4: 1900, 10: 4450, 20: 8600}, SRC_EST),
    ("Dr. Fixit Pidicrete URP", "Waterproofing", "Bonding Agent", 2, "Dr. Fixit", "kg",
     {1: 330, 5: 1350}, SRC_EST),
]

hardware = [  # (product, sub_category, brand, pack_label, price, pick_weight, price_source)
    # --- owner's top sellers ---
    # tower bolts: powder coated (cheapest) < aluminium < brass
    ("Tower Bolt 4 inch Powder Coated", "Door & Window Fittings", "Assorted", "1 pc", 35, 3, "EST"),
    ("Tower Bolt 6 inch Powder Coated", "Door & Window Fittings", "Assorted", "1 pc", 45, 4, "EST"),
    ("Tower Bolt 8 inch Powder Coated", "Door & Window Fittings", "Assorted", "1 pc", 60, 2, "EST"),
    ("Tower Bolt 4 inch Aluminium", "Door & Window Fittings", "Assorted", "1 pc", 80, 2, "EST"),
    ("Tower Bolt 6 inch Aluminium", "Door & Window Fittings", "Assorted", "1 pc", 120, 3, "EST"),
    ("Tower Bolt 8 inch Aluminium", "Door & Window Fittings", "Assorted", "1 pc", 160, 1.5, "EST"),
    ("Tower Bolt 4 inch Brass", "Door & Window Fittings", "Assorted", "1 pc", 250, 0.6, "EST"),
    ("Tower Bolt 6 inch Brass", "Door & Window Fittings", "Assorted", "1 pc", 350, 0.8, "EST"),
    ("Tower Bolt 8 inch Brass", "Door & Window Fittings", "Assorted", "1 pc", 450, 0.4, "EST"),
    # curtain fittings
    ("Curtain Bracket (pair)", "Curtain Fittings", "Assorted", "1 pair", 80, 8, "EST"),
    ("Curtain Rod SS 4 ft", "Curtain Fittings", "Assorted", "1 pc", 300, 1.5, "EST"),
    ("Curtain Rod SS 6 ft", "Curtain Fittings", "Assorted", "1 pc", 450, 1.0, "EST"),
    # door handles: aluminium and brass
    ("Door Handle 6 inch Aluminium", "Door & Window Fittings", "Assorted", "1 pc", 120, 4, "EST"),
    ("Door Handle 8 inch Aluminium", "Door & Window Fittings", "Assorted", "1 pc", 160, 2.5, "EST"),
    ("Door Handle 6 inch Brass", "Door & Window Fittings", "Assorted", "1 pc", 350, 1, "EST"),
    ("Door Handle 8 inch Brass", "Door & Window Fittings", "Assorted", "1 pc", 450, 0.6, "EST"),
    # hinges (all sizes): aluminium and brass
    ("Hinges 3 inch Aluminium (pair)", "Door & Window Fittings", "Assorted", "1 pair", 50, 4, "EST"),
    ("Hinges 4 inch Aluminium (pair)", "Door & Window Fittings", "Assorted", "1 pair", 70, 5, "EST"),
    ("Hinges 5 inch Aluminium (pair)", "Door & Window Fittings", "Assorted", "1 pair", 100, 2.5, "EST"),
    ("Hinges 3 inch Brass (pair)", "Door & Window Fittings", "Assorted", "1 pair", 180, 1, "EST"),
    ("Hinges 4 inch Brass (pair)", "Door & Window Fittings", "Assorted", "1 pair", 250, 1.2, "EST"),
    ("Hinges 5 inch Brass (pair)", "Door & Window Fittings", "Assorted", "1 pair", 350, 0.6, "EST"),
    # Godrej locks, sold at MRP
    ("Godrej Padlock 20 mm", "Locks", "Godrej", "1 pc", 200, 1.2, "GODREJ"),
    ("Godrej Padlock 50 mm", "Locks", "Godrej", "1 pc", 550, 1.0, "GODREJ"),
    ("Godrej Padlock 75 mm", "Locks", "Godrej", "1 pc", 850, 0.4, "EST"),
    ("Godrej Padlock 125 mm", "Locks", "Godrej", "1 pc", 1300, 0.15, "EST"),
    ("Godrej Lever Mortise Door Lock", "Locks", "Godrej", "1 pc", 610, 0.3, "GODREJ"),
    ("Godrej Mortise Door Lock 240 mm Brass", "Locks", "Godrej", "1 pc", 1440, 0.15, "GODREJ"),
    # --- other regular items (owner prices) ---
    ("M-Seal Small", "Adhesives", "Pidilite", "1 pc", 10, 2.5, "OWNER"),
    ("M-Seal White", "Adhesives", "Pidilite", "1 pc", 20, 1.5, "OWNER"),
    ("M-Seal Big", "Adhesives", "Pidilite", "1 pc", 30, 1.2, "OWNER"),
    ("Fevicol SH 1 kg", "Adhesives", "Pidilite", "1 kg", 330, 1.0, "EST"),
    ("Birla White Putty 1 kg", "Building Material", "Birla White", "1 kg", 50, 2, "OWNER"),
    ("White Cement 1 kg", "Building Material", "Birla White", "1 kg", 45, 2.5, "OWNER"),
    ("POP 1 kg", "Building Material", "Assorted", "1 kg", 30, 1.5, "OWNER"),
    ("POP 3 kg", "Building Material", "Assorted", "3 kg", 90, 0.8, "OWNER"),
    ("Wood Screws (pack of 50)", "Fasteners", "Assorted", "1 pack", 60, 2, "EST"),
    ("Wall Plugs (pack of 100)", "Fasteners", "Assorted", "1 pack", 50, 1.5, "EST"),
    # --- painting tools (owner prices; mostly sold with paint) ---
    ("Paint Brush 1 inch", "Painting Tools", "Assorted", "1 pc", 30, 1, "OWNER"),
    ("Paint Brush 2 inch", "Painting Tools", "Assorted", "1 pc", 50, 1, "OWNER"),
    ("Paint Brush 3 inch", "Painting Tools", "Assorted", "1 pc", 75, 1, "OWNER"),
    ("Paint Brush 4 inch", "Painting Tools", "Assorted", "1 pc", 100, 1, "OWNER"),
    ("Paint Brush 4 inch Premium", "Painting Tools", "Assorted", "1 pc", 200, 0.4, "OWNER"),
    ("Paint Roller 9 inch", "Painting Tools", "Asian Paints", "1 pc", 280, 0.5, "EST"),
    ("Putty Blade 1 inch", "Painting Tools", "Assorted", "1 pc", 10, 0.4, "OWNER"),
    ("Putty Blade 2 inch", "Painting Tools", "Assorted", "1 pc", 15, 0.5, "OWNER"),
    ("Putty Blade 3 inch", "Painting Tools", "Assorted", "1 pc", 20, 0.5, "OWNER"),
    ("Putty Blade 4 inch", "Painting Tools", "Assorted", "1 pc", 30, 0.8, "OWNER"),
    ("Putty Blade 6 inch", "Painting Tools", "Assorted", "1 pc", 35, 0.6, "OWNER"),
    ("Putty Blade 8 inch", "Painting Tools", "Assorted", "1 pc", 40, 0.4, "OWNER"),
    ("Sandpaper Red (sheet)", "Painting Tools", "Assorted", "1 sheet", 10, 1.5, "OWNER"),
    ("Sandpaper Black (sheet)", "Painting Tools", "Assorted", "1 sheet", 20, 1, "OWNER"),
    ("Masking Tape", "Painting Tools", "Assorted", "1 roll", 45, 0.6, "OWNER"),
    ("Cleaning Cloth", "Painting Tools", "Assorted", "1 pc", 50, 0.6, "OWNER"),
    ("Enamel Thinner 0.5 L", "Painting Tools", "Assorted", "0.5 L", 70, 0.6, "OWNER"),
    ("Enamel Thinner 1 L", "Painting Tools", "Assorted", "1 L", 130, 0.5, "OWNER"),
    ("NC Thinner 0.5 L", "Painting Tools", "Assorted", "0.5 L", 130, 0.3, "OWNER"),
    ("NC Thinner 1 L", "Painting Tools", "Assorted", "1 L", 250, 0.2, "OWNER"),
]
HW_SRC = {"OWNER": "Owner (questionnaire)",
          "GODREJ": "Godrej MRP from online listings (Moglix / McCoy Mart); shop sells at MRP",
          "EST": "Typical Bengaluru retail price (to confirm with owner)"}
TOOL_NAMES = [h[0] for h in hardware if h[1] == "Painting Tools"]
HW_WEIGHTS = {h[0]: h[5] for h in hardware}
BRUSHES = [h[0] for h in hardware if h[0].startswith("Paint Brush")]

ROFF = "Roff (Pidilite)"
SRC_ROFF = "Published retail price (Flipkart / IndiaMART / TradeIndia), to confirm with owner"
roff_items = [  # (product, category, sub_category, unit, {pack: price})
    ("Roff Waterproof Cement", "Waterproofing", "Waterproof Cement", "kg", {20: 495}),
    ("Roff Liquid (Tile Mate Additive)", "Waterproofing", "Polymer Additive", "L", {1: 135}),
    ("Roff Rainbow Tile Mate Grout", "Tile Care", "Tile Grout", "kg", {1: 150}),
    ("Roff Tile Cleaner (Acid)", "Tile Care", "Tile Cleaner", "L", {1: 210}),
]

OWNER_PRICES = {  # (product, pack) -> owner-quoted selling price
    ("Tractor Emulsion", 1): 220,
    ("Tractor Emulsion", 4): 780,
    ("Tractor Emulsion", 10): 1800,
    ("Tractor Emulsion", 20): 2650,
    ("Apcolite Premium Emulsion", 1): 380,
}

CAT_CODE = {"Interior Emulsion": "IE", "Exterior Emulsion": "EE", "Primer": "PR",
            "Enamel": "EN", "Putty": "PT", "Distemper": "DS", "Waterproofing": "WP",
            "Hardware": "HW", "Tile Care": "TC"}


def round5(x):
    return int(5 * round(x / 5))


products = []  # list of dicts
counters = {}
rng_margin = random.Random(7)
for name, cat, sub, tier, brand, unit, packs, src in catalogue:
    disc = WP_DISCOUNT if cat == "Waterproofing" else PAINT_DISCOUNT
    margin = round(rng_margin.uniform(0.030, 0.040), 3)  # owner: 3-4% on paints & waterproofing
    for pack, mrp in packs.items():
        code = CAT_CODE[cat]
        counters[code] = counters.get(code, 0) + 1
        pid = f"{code}{counters[code]:03d}"
        if (name, pack) in OWNER_PRICES:
            price, psrc = OWNER_PRICES[(name, pack)], "Owner (questionnaire)"
        else:
            price, psrc = round5(mrp * disc), src
        products.append(dict(Product_ID=pid, Brand=brand, Category=cat, Sub_Category=sub,
                             Tier=["", "Economy", "Premium", "Luxury"][tier] if cat in
                             ("Interior Emulsion", "Exterior Emulsion") else "",
                             Product_Name=name, Pack_Size=pack, Unit=unit,
                             Pack_Label=f"{pack} {unit}", MRP=mrp, Selling_Price=price,
                             Price_Source=psrc, Margin_Pct=margin))
for name, cat, sub, unit, packs in roff_items:
    for pack, price in packs.items():
        code = CAT_CODE[cat]
        counters[code] = counters.get(code, 0) + 1
        products.append(dict(Product_ID=f"{code}{counters[code]:03d}", Brand=ROFF, Category=cat,
                             Sub_Category=sub, Tier="", Product_Name=name, Pack_Size=pack, Unit=unit,
                             Pack_Label=f"{pack} {unit}", MRP=price, Selling_Price=price,
                             Price_Source=SRC_ROFF, Margin_Pct=round(rng_margin.uniform(0.030, 0.040), 3)))
for name, sub, brand, label, price, _w, hsrc in hardware:
    counters["HW"] = counters.get("HW", 0) + 1
    pid = f"HW{counters['HW']:03d}"
    products.append(dict(Product_ID=pid, Brand=brand, Category="Hardware", Sub_Category=sub,
                         Tier="", Product_Name=name, Pack_Size=1, Unit="pc",
                         Pack_Label=label, MRP=price, Selling_Price=round5(price * HW_DISCOUNT),
                         Price_Source=HW_SRC[hsrc],
                         Margin_Pct=round(rng_margin.uniform(0.020, 0.030), 3)))

by_name = {}
for p in products:
    by_name.setdefault(p["Product_Name"], {})[p["Pack_Size"]] = p
HW_NAMES = [h[0] for h in hardware]

# ----------------------------------------------------------------------------
# ASSUMPTIONS (from owner questionnaire, quantified)
# ----------------------------------------------------------------------------
BASE_BILLS_PER_DAY = 55                     # owner said ~70; 55 makes the year come to ~Rs 80 lakh (owner)
TARGET_YEARLY_SALES = 8_000_000             # owner: yearly sales about Rs 80 lakh
MONTH_FACTOR = {1: 1.10, 2: 1.10, 3: 1.15, 4: 0.95, 5: 0.90, 6: 0.80,
                7: 0.75, 8: 0.85, 9: 1.10, 10: 1.30, 11: 1.15, 12: 0.95}
DOW_FACTOR = {0: 0.90, 1: 0.95, 2: 0.95, 3: 1.00, 4: 1.05, 5: 1.20, 6: 0.80}   # Mon..Sun
SUNDAYS_CLOSED_PER_MONTH = 1                # owner: open most Sundays, closed when family is out
FESTIVAL_WINDOWS = [  # (start, end, uplift, label)
    (dt.date(2025, 3, 17), dt.date(2025, 3, 29), 1.10, "Pre-Ugadi (Ugadi 30 Mar 2025)"),
    (dt.date(2025, 9, 22), dt.date(2025, 10, 1), 1.15, "Navratri (22 Sep - 1 Oct 2025)"),
    (dt.date(2025, 10, 6), dt.date(2025, 10, 19), 1.20, "Pre-Diwali (Diwali 20 Oct 2025)"),
]
CUSTOMER_MIX = {"Walk-in": 0.80, "Painter": 0.17, "Contractor": 0.03}
PAYMENT_MIX = {
    "Walk-in":    {"UPI": 0.72, "Cash": 0.25, "Card": 0.03},
    "Painter":    {"UPI": 0.65, "Cash": 0.34, "Card": 0.01},
    "Contractor": {"UPI": 0.70, "Cash": 0.28, "Card": 0.02},
}
BASKET_MIX = {  # what a bill is mainly for
    "Walk-in":    {"Hardware only": 0.80, "Interior painting": 0.06, "Enamel job": 0.05,
                   "Putty / Distemper": 0.03, "Waterproofing": 0.02, "Tile work": 0.02,
                   "Exterior painting": 0.01, "Primer only": 0.01},
    "Painter":    {"Interior painting": 0.26, "Exterior painting": 0.08, "Enamel job": 0.12,
                   "Putty / Distemper": 0.15, "Primer only": 0.10, "Hardware only": 0.25,
                   "Waterproofing": 0.07, "Tile work": 0.07},
    "Contractor": {"Interior painting": 0.25, "Exterior painting": 0.15, "Putty / Distemper": 0.15,
                   "Primer only": 0.10, "Waterproofing": 0.12, "Tile work": 0.13, "Hardware only": 0.10},
}
# category seasonality: waterproofing peaks pre-monsoon, exterior dips in monsoon
SEASON_ADJ = {
    "Waterproofing":     {4: 1.8, 5: 1.9, 6: 1.5, 10: 0.6, 11: 0.6, 12: 0.6, 1: 0.7},
    "Exterior painting": {6: 0.5, 7: 0.4, 8: 0.6, 1: 1.2, 2: 1.3, 3: 1.3, 11: 1.1, 12: 1.1},
}
INT_TIER = {  # owner: Tractor Emulsion sells the most
    "Walk-in":    {"Tractor Emulsion": 0.45, "Apcolite Premium Emulsion": 0.28,
                   "Royale Luxury Emulsion": 0.12, "Royale Matt": 0.05, "Royale Shyne": 0.10},
    "Painter":    {"Tractor Emulsion": 0.55, "Apcolite Premium Emulsion": 0.27,
                   "Royale Luxury Emulsion": 0.09, "Royale Matt": 0.03, "Royale Shyne": 0.06},
    "Contractor": {"Tractor Emulsion": 0.62, "Apcolite Premium Emulsion": 0.24,
                   "Royale Luxury Emulsion": 0.08, "Royale Matt": 0.02, "Royale Shyne": 0.04},
}
EXT_TIER = {"Ace Exterior Emulsion": 0.40, "Apex Weatherproof Emulsion": 0.30, "Apex Shyne": 0.10,
            "Apex Ultima": 0.10, "SmartCare Damp Proof": 0.10}
LITRE_PACKS = {"Walk-in": {1: 0.68, 4: 0.30, 10: 0.02, 20: 0.00},
               "Painter": {1: 0.40, 4: 0.52, 10: 0.06, 20: 0.02},
               "Contractor": {1: 0.20, 4: 0.50, 10: 0.20, 20: 0.10}}
OTHER_PACKS = {"Walk-in": [0.75, 0.22, 0.03, 0.00], "Painter": [0.40, 0.45, 0.12, 0.03],
               "Contractor": [0.25, 0.40, 0.25, 0.10]}
QTY = {"Walk-in": {1: 0.93, 2: 0.07},
       "Painter": {1: 0.80, 2: 0.17, 3: 0.03},
       "Contractor": {1: 0.65, 2: 0.25, 3: 0.10}}


def pick(d):
    r = rng.random() * sum(d.values())
    acc = 0
    for k, w in d.items():
        acc += w
        if r <= acc:
            return k
    return k


def poisson(lam):
    # Knuth for moderate lambda via normal approx when large
    if lam > 30:
        return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))
    L, k, p = math.exp(-lam), 0, 1.0
    while p > L:
        k += 1
        p *= rng.random()
    return k - 1


def pack_for(name, ctype):
    avail = by_name[name]
    if set(avail) == {1, 4, 10, 20}:
        return pick(LITRE_PACKS[ctype])
    if set(avail) == {1, 4}:
        return pick({"Walk-in": {1: .88, 4: .12}, "Painter": {1: .60, 4: .40},
                     "Contractor": {1: .30, 4: .70}}[ctype])
    keys = sorted(avail)
    weights = OTHER_PACKS[ctype][:len(keys)]
    return pick(dict(zip(keys, weights)))


def line(name, ctype, qty=None, pack=None):
    pack = pack if pack is not None else (1 if name in HW_NAMES else pack_for(name, ctype))
    q = qty if qty is not None else pick(QTY[ctype])
    return (by_name[name][pack], q)


def build_basket(btype, ctype):
    items = []
    tools = lambda n: [line(pick({t: HW_WEIGHTS[t] for t in TOOL_NAMES}), ctype, qty=pick({1: .7, 2: .25, 3: .05}))
                       for _ in range(n)]
    if btype == "Hardware only":
        for _ in range(pick({1: 0.88, 2: 0.12})):
            items.append(line(pick(HW_WEIGHTS), ctype, qty=pick({1: .85, 2: .15})))
    elif btype == "Interior painting":
        items.append(line(pick(INT_TIER[ctype]), ctype))
        if rng.random() < 0.35:
            items.append(line("TruCare Interior Wall Primer (WT)", ctype))
        if rng.random() < 0.25:
            items.append(line(rng.choice(["TruCare Wall Putty (Bag)", "Acrylic Wall Putty (Bucket)"]), ctype))
        if rng.random() < 0.45:
            items += tools(pick({1: .7, 2: .3}))
    elif btype == "Exterior painting":
        items.append(line(pick(EXT_TIER), ctype))
        if rng.random() < 0.50:
            items.append(line("TruCare Exterior Wall Primer", ctype))
        if rng.random() < 0.30:
            items += tools(1)
    elif btype == "Enamel job":
        items.append(line(pick({"Apcolite Premium Gloss Enamel": .75,
                                "Apcolite Premium Satin Enamel": .25}), ctype))
        if rng.random() < 0.50:
            items.append(line(pick({"Enamel Thinner 0.5 L": .6, "Enamel Thinner 1 L": .4}), ctype, qty=1))
        if rng.random() < 0.40:
            items.append(line(rng.choice(BRUSHES[:3]), ctype, qty=1))
    elif btype == "Putty / Distemper":
        items.append(line(pick({"TruCare Wall Putty (Bag)": .45, "Acrylic Wall Putty (Bucket)": .20,
                                "Tractor Uno Acrylic Distemper": .22,
                                "Tractor Synthetic Distemper": .13}), ctype))
        if rng.random() < 0.30:
            items.append(line("Putty Blade 4 inch", ctype, qty=1))
    elif btype == "Primer only":
        items.append(line(pick({"TruCare Interior Wall Primer (WT)": .6,
                                "TruCare Exterior Wall Primer": .4}), ctype))
    elif btype == "Waterproofing":
        nm = pick({"Dr. Fixit Pidiproof LW+": .42, "Dr. Fixit Raincoat Classic": .08,
                   "Dr. Fixit Pidicrete URP": .12, "SmartCare Damp Proof": .10,
                   "Roff Waterproof Cement": .15, "Roff Liquid (Tile Mate Additive)": .13})
        items.append(line(nm, ctype))
        if rng.random() < 0.25:
            items.append(line("White Cement 1 kg", ctype, qty=pick({1: .5, 2: .3, 5: .2})))
    elif btype == "Tile work":
        items.append(line("Roff Rainbow Tile Mate Grout", ctype, pack=1,
                          qty=pick({1: .45, 2: .30, 3: .15, 5: .10})))
        if rng.random() < 0.45:
            items.append(line("Roff Tile Cleaner (Acid)", ctype, pack=1, qty=pick({1: .8, 2: .2})))
        if ctype != "Walk-in" and rng.random() < 0.40:
            items.append(line("Roff Waterproof Cement", ctype, pack=20))
        if rng.random() < 0.20:
            items.append(line("Roff Liquid (Tile Mate Additive)", ctype, pack=1, qty=1))
    # merge duplicate products in a bill
    merged = {}
    for p, q in items:
        merged[p["Product_ID"]] = (p, merged.get(p["Product_ID"], (p, 0))[1] + q)
    return list(merged.values())


def _valid(y, m, x):
    try:
        dt.date(y, m, x)
        return True
    except ValueError:
        return False


def festival_factor(d):
    f = 1.0
    for s, e, up, _ in FESTIVAL_WINDOWS:
        if s <= d <= e:
            f *= up
    return f


# owner: open most Sundays; closed on a Sunday when the family goes out (assume 1 per month)
_cal = random.Random(11)
CLOSED_SUNDAYS = set()
for m in range(1, 13):
    suns = [dt.date(2025, m, x) for x in range(1, 32)
            if _valid(2025, m, x) and dt.date(2025, m, x).weekday() == 6]
    CLOSED_SUNDAYS.update(_cal.sample(suns, SUNDAYS_CLOSED_PER_MONTH))

rows = []
bill_seq = 0
d = dt.date(2025, 1, 1)
while d <= dt.date(2025, 12, 31):
    if d in CLOSED_SUNDAYS:
        d += dt.timedelta(days=1)
        continue
    lam = BASE_BILLS_PER_DAY * MONTH_FACTOR[d.month] * DOW_FACTOR[d.weekday()] * festival_factor(d)
    for _ in range(poisson(lam)):
        bill_seq += 1
        bill_no = f"PH25-{bill_seq:06d}"
        ctype = pick(CUSTOMER_MIX)
        pay = pick(PAYMENT_MIX[ctype])
        mix = dict(BASKET_MIX[ctype])
        for b, adj in SEASON_ADJ.items():
            if b in mix:
                mix[b] *= adj.get(d.month, 1.0)
        btype = pick(mix)
        for ln, (p, q) in enumerate(build_basket(btype, ctype), start=1):
            amt = p["Selling_Price"] * q
            rows.append(dict(
                Bill_No=bill_no, Bill_Date=d, Month_No=d.month, Month=d.strftime("%b"),
                Day_Name=d.strftime("%a"), Customer_Type=ctype, Payment_Mode=pay,
                Line_No=ln, Product_ID=p["Product_ID"], Brand=p["Brand"], Category=p["Category"],
                Sub_Category=p["Sub_Category"], Tier=p["Tier"], Product_Name=p["Product_Name"],
                Pack_Size=p["Pack_Label"], Quantity=q, Unit_Price=p["Selling_Price"],
                Line_Amount=amt, Margin_Pct=p["Margin_Pct"],
                Margin_Amount=round(amt * p["Margin_Pct"], 2)))
    d += dt.timedelta(days=1)

if __name__ == "__main__":
    import json
    tot = sum(r["Line_Amount"] for r in rows)
    print(json.dumps({"products": len(products), "bills": bill_seq, "lines": len(rows),
                      "revenue": tot, "avg_bill": tot / bill_seq}, indent=1))
