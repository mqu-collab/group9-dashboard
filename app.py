import hashlib
import re
import textwrap
from pathlib import Path

import dash
from dash import dcc, html, Input, Output, State, ctx, no_update, ALL
import dash_bootstrap_components as dbc
import dash_ag_grid as dag
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ==============================================================================
# 1. SOFT PASTEL PALETTE, BRAND IDENTITY & MULTI-MENU HARMONIZATION
# ==============================================================================
BASE_DIR = Path(__file__).parent

PASTEL = {
    "bg": "#F8F9FA",
    "card": "#FFFFFF",
    "title": "#1A202C",        # High-contrast dark charcoal for headings
    "text": "#2D3748",         # Soft charcoal for body text
    "muted": "#64748B",        # Calm slate gray
    "grid": "#EDF2F7",         # Minimal faint gridlines
    # Distinct Brand & Semantic Pastels
    "gold": "#E5B85B",         # McDonald's US (Soft Warm Gold)
    "coral": "#DC8570",        # McDonald's India / Alerts (Muted Terracotta Coral)
    "blue": "#6C8EAD",         # Burger King US / Primary UI (Soft Slate Blue)
    "sage": "#8FB996",         # Positive / Protein / Healthy Swaps (Muted Sage)
    "lavender": "#A69CAC",     # Secondary Accent (Dusty Lavender)
    "peach": "#E8B4A0",        # Warm Peach / Sand
    # Accessible Tints & Text Pairs
    "gold_tint": "#FDF8EC",
    "gold_text": "#876114",
    "coral_tint": "#FDF2EF",
    "coral_text": "#9A4430",
    "blue_tint": "#EEF4F9",
    "blue_text": "#385570",
    "sage_tint": "#F0F7F2",
    "sage_text": "#3D6B47",
    "lavender_tint": "#F5F3F7",
    "lavender_text": "#5C5363",
    "peach_tint": "#FCF5F2",
    "peach_text": "#8F5641",
}

# Distinct, consistent identity for all 3 entities across every chart, badge & card
BRAND_META = {
    "McDonald's US": {
        "brand_name": "McDonald's",
        "country_badge": "🇺🇸 US",
        "flag": "🇺🇸",
        "display": "McDonald's (US) 🇺🇸",
        "short_display": "McD US 🇺🇸",
        "logo_file": "mcdonalds_logo.png",
        "monogram": "M",
        "color": PASTEL["gold"],
        "tint": PASTEL["gold_tint"],
        "text_color": PASTEL["gold_text"],
        "border": "#EED49B",
    },
    "McDonald's India": {
        "brand_name": "McDonald's",
        "country_badge": "🇮🇳 India",
        "flag": "🇮🇳",
        "display": "McDonald's (India) 🇮🇳",
        "short_display": "McD India 🇮🇳",
        "logo_file": "mcdonalds_logo.png",
        "monogram": "M",
        "color": PASTEL["coral"],
        "tint": PASTEL["coral_tint"],
        "text_color": PASTEL["coral_text"],
        "border": "#F0B9AC",
    },
    "Burger King US": {
        "brand_name": "Burger King",
        "country_badge": "🇺🇸 US",
        "flag": "🇺🇸",
        "display": "Burger King (US) 🇺🇸",
        "short_display": "BK US 🇺🇸",
        "logo_file": "burger_king_logo.png",
        "monogram": "BK",
        "color": PASTEL["blue"],
        "tint": PASTEL["blue_tint"],
        "text_color": PASTEL["blue_text"],
        "border": "#B8CFE2",
    },
}

BRAND_COLORS = {k: v["color"] for k, v in BRAND_META.items()}
BRAND_DISPLAY_COLORS = {v["display"]: v["color"] for v in BRAND_META.values()}
BRAND_DISPLAY_TO_KEY = {v["display"]: k for k, v in BRAND_META.items()}

PASTEL_SEQ = [
    PASTEL["gold"],
    PASTEL["coral"],
    PASTEL["blue"],
    PASTEL["sage"],
    PASTEL["lavender"],
]

PASTEL_CONTINUOUS = [
    "#F7F9FB",
    "#F4EAD5",
    "#E8B4A0",
    "#DC8570",
    "#C26E5B",
]

FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"

DEFAULT_TARGETS = {
    "Calories": 2000.0,
    "Sugars": 50.0,
    "Sodium": 2300.0,
    "Sat_Fat": 20.0,
    "Total_Fat": 78.0,
    "Protein": 50.0,
}

TARGET_PRESETS = {
    "fda": {
        "label": "FDA Standard (2,000 kcal)",
        "Calories": 2000, "Sugars": 50, "Sodium": 2300, "Sat_Fat": 20, "Protein": 50,
    },
    "lean": {
        "label": "Lean / Cut (1,600 kcal)",
        "Calories": 1600, "Sugars": 35, "Sodium": 1800, "Sat_Fat": 15, "Protein": 90,
    },
    "active": {
        "label": "High-Protein / Active (2,500 kcal)",
        "Calories": 2500, "Sugars": 60, "Sodium": 2300, "Sat_Fat": 25, "Protein": 140,
    },
}

METRIC_CONFIG = {
    "Sugars": {
        "label": "Sugars (g)",
        "short": "Sugar",
        "unit": "g",
        "fda": 50.0,
        "per100_col": "Sugars_Per_100Cal",
        "per100_label": "Sugars per 100 kcal (g)",
        "per100_short": "Sugar per 100 kcal",
        "per100_unit": "g/100 kcal",
    },
    "Calories": {
        "label": "Calories (kcal)",
        "short": "Calories",
        "unit": "kcal",
        "fda": 2000.0,
        "per100_col": "Calories",
        "per100_label": "Calories per Serving (kcal)",
        "per100_short": "Calories",
        "per100_unit": "kcal",
    },
    "Sodium": {
        "label": "Sodium (mg)",
        "short": "Sodium",
        "unit": "mg",
        "fda": 2300.0,
        "per100_col": "Sodium_Per_100Cal",
        "per100_label": "Sodium per 100 kcal (mg)",
        "per100_short": "Sodium per 100 kcal",
        "per100_unit": "mg/100 kcal",
    },
    "Total_Fat": {
        "label": "Total Fat (g)",
        "short": "Total Fat",
        "unit": "g",
        "fda": 78.0,
        "per100_col": "Total_Fat_Per_100Cal",
        "per100_label": "Total Fat per 100 kcal (g)",
        "per100_short": "Total Fat per 100 kcal",
        "per100_unit": "g/100 kcal",
    },
    "Protein": {
        "label": "Protein (g)",
        "short": "Protein",
        "unit": "g",
        "fda": 50.0,
        "per100_col": "Protein_Per_100Cal",
        "per100_label": "Protein per 100 kcal (g)",
        "per100_short": "Protein per 100 kcal",
        "per100_unit": "g/100 kcal",
    },
    "Protein_Per_100Cal": {
        "label": "Protein Efficiency (g / 100 kcal)",
        "short": "Protein Efficiency",
        "unit": "g/100 kcal",
        "fda": None,
        "per100_col": "Protein_Per_100Cal",
        "per100_label": "Protein Efficiency (g / 100 kcal)",
        "per100_short": "Protein Efficiency",
        "per100_unit": "g/100 kcal",
    },
}

KPI_OPTIONS = {
    "count": {
        "label": "Items Analyzed",
        "icon": "bi bi-collection",
        "accent": PASTEL["blue"],
        "tint": PASTEL["blue_tint"],
        "icon_color": PASTEL["blue_text"],
        "tooltip": "Total menu items matching your active brand, category, and calorie filters.",
    },
    "calories": {
        "label": "Average Calories",
        "icon": "bi bi-fire",
        "accent": PASTEL["gold"],
        "tint": PASTEL["gold_tint"],
        "icon_color": PASTEL["gold_text"],
        "tooltip": "Mean calories per serving compared against the 3-brand catalog average and a 2,000 kcal daily diet.",
    },
    "sugar": {
        "label": "Average Sugar",
        "icon": "bi bi-droplet-half",
        "accent": PASTEL["coral"],
        "tint": PASTEL["coral_tint"],
        "icon_color": PASTEL["coral_text"],
        "tooltip": "Mean sugars (or sugar per 100 kcal in Density mode). FDA recommended daily limit is 50g.",
    },
    "sodium": {
        "label": "Average Sodium",
        "icon": "bi bi-exclamation-diamond",
        "accent": PASTEL["lavender"],
        "tint": PASTEL["lavender_tint"],
        "icon_color": PASTEL["lavender_text"],
        "tooltip": "Mean sodium in mg (or mg per 100 kcal in Density mode). FDA daily limit is 2,300mg.",
    },
    "protein": {
        "label": "Average Protein",
        "icon": "bi bi-lightning-charge",
        "accent": PASTEL["sage"],
        "tint": PASTEL["sage_tint"],
        "icon_color": PASTEL["sage_text"],
        "tooltip": "Mean protein content. Higher values versus the catalog average are highlighted in muted sage.",
    },
    "satfat": {
        "label": "Average Saturated Fat",
        "icon": "bi bi-heart-pulse",
        "accent": PASTEL["peach"],
        "tint": PASTEL["peach_tint"],
        "icon_color": PASTEL["peach_text"],
        "tooltip": "Mean saturated fat per serving compared against the FDA 20g daily limit.",
    },
    "high_risk": {
        "label": "High-Impact Share",
        "icon": "bi bi-shield-exclamation",
        "accent": PASTEL["coral"],
        "tint": PASTEL["coral_tint"],
        "icon_color": PASTEL["coral_text"],
        "tooltip": "Share of matching items delivering ≥50% of daily Sugar (≥25g) or Sodium (≥1,150mg) in a single serving.",
    },
    "outlier": {
        "label": "Top Metric Outlier",
        "icon": "bi bi-award",
        "accent": PASTEL["lavender"],
        "tint": PASTEL["lavender_tint"],
        "icon_color": PASTEL["lavender_text"],
        "tooltip": "Single highest-scoring item in your current filter for the selected Focus Metric and Nutrient Basis.",
    },
}
DEFAULT_KPIS = ["count", "calories", "sugar", "outlier"]


def resolve_metric(metric_key: str, density_mode: str):
    cfg = METRIC_CONFIG[metric_key]
    if density_mode == "per100" and metric_key != "Calories":
        return {
            "col": cfg["per100_col"],
            "label": cfg["per100_label"],
            "short": cfg["per100_short"],
            "unit": cfg["per100_unit"],
            "fda": None,
            "is_density": True,
        }
    return {
        "col": metric_key,
        "label": cfg["label"],
        "short": cfg["short"],
        "unit": cfg["unit"],
        "fda": cfg["fda"],
        "is_density": metric_key == "Protein_Per_100Cal",
    }


def clean_item_name(name: str) -> str:
    s = str(name).strip()
    s = s.replace("’", "'").replace("–", "-").replace("BURRITOΡ", "BURRITO")
    replacements = [
        (r"\bOragne\b", "Orange"),
        (r"\bMoroccon\b", "Moroccan"),
        (r"\bMachiato\b", "Macchiato"),
        (r"\bdiping sauce\b", "Dipping Sauce"),
        (r"\bFILLET-O-FISH\b", "Filet-O-Fish"),
        (r"\bMc chicken\b", "McChicken"),
        (r"\bMc Spicy\b", "McSpicy"),
        (r"\bMc Muffin\b", "McMuffin"),
        (r"\bPiri piri\b", "Piri Piri"),
        (r"\bKebab naan\b", "Kebab Naan"),
        (r"\bMix Berry Cooler\b", "Mixed Berry Cooler"),
        (r"\(1oz\)", "(1 oz)"),
        (r"\bwith egg\b", "with Egg"),
        (r"\bplatter\b", "Platter"),
        (r"\bSoft serve cone\b", "Soft Serve Cone"),
    ]
    for pattern, repl in replacements:
        s = re.sub(pattern, repl, s, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", s).strip()


def wrap_label(text: str, width: int = 28, max_lines: int = 2) -> str:
    lines = textwrap.wrap(str(text), width=width, break_long_words=False)
    if len(lines) <= max_lines:
        return "<br>".join(lines)
    return "<br>".join(lines[: max_lines - 1] + [" ".join(lines[max_lines - 1 :])])


def _map_mcd_us_category(row):
    cat = str(row["Original_Category"]).strip()
    item = str(row["Item"]).lower()
    if any(k in item for k in ["cookie", "apple pie", "sundae", "mcflurry", "cone", "parfait"]):
        return "Desserts & Cookies"
    mapping = {
        "Breakfast": "Breakfast",
        "Beef & Pork": "Burgers & Mains",
        "Chicken & Fish": "Chicken & Fish",
        "Desserts": "Desserts & Cookies",
        "Coffee & Tea": "Coffee & Shakes",
        "Smoothies & Shakes": "Coffee & Shakes",
        "Beverages": "Beverages",
        "Salads": "Sides, Salads & Condiments",
        "Snacks & Sides": "Sides, Salads & Condiments",
    }
    return mapping.get(cat, "Other")


def _map_mcd_india_category(row):
    cat = str(row["Original_Category"]).strip()
    item = str(row["Item"]).lower()
    if any(k in item for k in [
        "soft serve", "mcswirl", "mcflurry", "blackforest",
        "chocochips muffin", "brownie", "cookie",
    ]):
        return "Desserts & Cookies"
    if cat == "Desserts Menu":
        return "Desserts & Cookies"
    if any(k in item for k in [
        "espresso", "americano", "cappuccino", "latte", "flat white", "mocha",
        "coffee", "tea", "frappe", "shake", "smoothie", "hot chocolate", "babycino", "cooler",
    ]):
        return "Coffee & Shakes"
    if cat == "Beverages Menu" or "sweet lime beverage" in item:
        return "Beverages"
    if cat == "Condiments Menu" or any(k in item for k in ["fries", "wedges"]):
        return "Sides, Salads & Condiments"
    if cat == "Breakfast Menu":
        return "Breakfast"
    if any(k in item for k in ["chicken", "fish", "strips", "mcnuggets"]):
        return "Chicken & Fish"
    return "Burgers & Mains"


def _map_bk_category(row):
    cat = str(row["Original_Category"]).strip()
    item = str(row["Item"]).lower()
    if any(k in item for k in ["packet", "sauce", "syrup", "american cheese (slice)"]):
        return "Sides, Salads & Condiments"
    if cat == "Breakfast":
        return "Breakfast"
    if cat == "Chicken" or "fish" in item or "nuggets" in item:
        return "Chicken & Fish"
    return "Burgers & Mains"


def _deterministic_jitter(key: str) -> float:
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()[:8]
    return (int(digest, 16) / 0xFFFFFFFF) * 2.0 - 1.0


def load_all_data():
    frames = []

    # 1. McDonald's US (menu.csv)
    mcd_us_path = BASE_DIR / "menu.csv"
    if mcd_us_path.exists():
        raw = pd.read_csv(mcd_us_path)
        mcd_us = pd.DataFrame({
            "Brand": "McDonald's US",
            "Country": "United States",
            "Item": raw["Item"].apply(clean_item_name),
            "Original_Category": raw["Category"].astype(str).str.strip(),
            "Serving_Size": raw["Serving Size"].astype(str) if "Serving Size" in raw.columns else "",
            "Calories": pd.to_numeric(raw["Calories"], errors="coerce"),
            "Total_Fat": pd.to_numeric(raw["Total Fat"], errors="coerce"),
            "Sat_Fat": pd.to_numeric(raw["Saturated Fat"], errors="coerce"),
            "Trans_Fat": pd.to_numeric(raw["Trans Fat"], errors="coerce"),
            "Cholesterol": pd.to_numeric(raw["Cholesterol"], errors="coerce"),
            "Sodium": pd.to_numeric(raw["Sodium"], errors="coerce"),
            "Carbs": pd.to_numeric(raw["Carbohydrates"], errors="coerce"),
            "Sugars": pd.to_numeric(raw["Sugars"], errors="coerce"),
            "Added_Sugars": float("nan"),
            "Protein": pd.to_numeric(raw["Protein"], errors="coerce"),
        })
        mcd_us["Category"] = mcd_us.apply(_map_mcd_us_category, axis=1)
        frames.append(mcd_us)

    # 2. McDonald's India (India_Menu.csv)
    india_path = BASE_DIR / "India_Menu.csv"
    if india_path.exists():
        raw = pd.read_csv(india_path)
        mcd_in = pd.DataFrame({
            "Brand": "McDonald's India",
            "Country": "India",
            "Item": raw["Menu Items"].apply(clean_item_name),
            "Original_Category": raw["Menu Category"].astype(str).str.strip(),
            "Serving_Size": raw["Per Serve Size"].astype(str) if "Per Serve Size" in raw.columns else "",
            "Calories": pd.to_numeric(raw["Energy (kCal)"], errors="coerce"),
            "Total_Fat": pd.to_numeric(raw["Total fat (g)"], errors="coerce"),
            "Sat_Fat": pd.to_numeric(raw["Sat Fat (g)"], errors="coerce"),
            "Trans_Fat": pd.to_numeric(raw["Trans fat (g)"], errors="coerce"),
            "Cholesterol": pd.to_numeric(raw["Cholesterols (mg)"], errors="coerce"),
            "Sodium": pd.to_numeric(raw["Sodium (mg)"], errors="coerce"),
            "Carbs": pd.to_numeric(raw["Total carbohydrate (g)"], errors="coerce"),
            "Sugars": pd.to_numeric(raw["Total Sugars (g)"], errors="coerce"),
            "Added_Sugars": pd.to_numeric(raw["Added Sugars (g)"], errors="coerce"),
            "Protein": pd.to_numeric(raw["Protein (g)"], errors="coerce"),
        })
        mcd_in["Category"] = mcd_in.apply(_map_mcd_india_category, axis=1)
        frames.append(mcd_in)

    # 3. Burger King US (burger-king-menu.csv)
    bk_path = BASE_DIR / "burger-king-menu.csv"
    if bk_path.exists():
        raw = pd.read_csv(bk_path)
        raw["Item"] = raw["Item"].apply(clean_item_name)
        raw = raw.drop_duplicates(subset=["Item"], keep="first").reset_index(drop=True)
        bk_us = pd.DataFrame({
            "Brand": "Burger King US",
            "Country": "United States",
            "Item": raw["Item"],
            "Original_Category": raw["Category"].astype(str).str.strip(),
            "Serving_Size": "Standard Serving",
            "Calories": pd.to_numeric(raw["Calories"], errors="coerce"),
            "Total_Fat": pd.to_numeric(raw["Fat (g)"], errors="coerce"),
            "Sat_Fat": pd.to_numeric(raw["Saturated Fat (g)"], errors="coerce"),
            "Trans_Fat": pd.to_numeric(raw["Trans Fat (g)"], errors="coerce"),
            "Cholesterol": pd.to_numeric(raw["Cholesterol (mg)"], errors="coerce"),
            "Sodium": pd.to_numeric(raw["Sodium (mg)"], errors="coerce"),
            "Carbs": pd.to_numeric(raw["Total Carb (g)"], errors="coerce"),
            "Sugars": pd.to_numeric(raw["Sugars (g)"], errors="coerce"),
            "Added_Sugars": float("nan"),
            "Protein": pd.to_numeric(raw["Protein (g)"], errors="coerce"),
        })
        bk_us["Category"] = bk_us.apply(_map_bk_category, axis=1)
        frames.append(bk_us)

    if not frames:
        raise FileNotFoundError(
            "No CSV datasets found. Place menu.csv, India_Menu.csv, and burger-king-menu.csv next to app.py."
        )

    combined = pd.concat(frames, ignore_index=True)

    for col in ["Calories", "Total_Fat", "Sat_Fat", "Trans_Fat", "Cholesterol", "Sodium", "Carbs", "Sugars", "Protein"]:
        combined[col] = combined[col].fillna(0.0).clip(lower=0.0)

    combined["Brand_Display"] = combined["Brand"].map(lambda b: BRAND_META[b]["display"])
    combined["Pct_Daily_Cal"] = (combined["Calories"] / DEFAULT_TARGETS["Calories"]) * 100.0
    combined["Pct_Daily_Sugar"] = (combined["Sugars"] / DEFAULT_TARGETS["Sugars"]) * 100.0
    combined["Pct_Daily_Sodium"] = (combined["Sodium"] / DEFAULT_TARGETS["Sodium"]) * 100.0
    combined["Pct_Daily_SatFat"] = (combined["Sat_Fat"] / DEFAULT_TARGETS["Sat_Fat"]) * 100.0
    combined["Pct_Daily_Fat"] = (combined["Total_Fat"] / DEFAULT_TARGETS["Total_Fat"]) * 100.0
    combined["Pct_Daily_Protein"] = (combined["Protein"] / DEFAULT_TARGETS["Protein"]) * 100.0

    pos_cal = combined["Calories"] > 0
    for src_col, dst_col in [
        ("Sugars", "Sugars_Per_100Cal"),
        ("Sodium", "Sodium_Per_100Cal"),
        ("Total_Fat", "Total_Fat_Per_100Cal"),
        ("Sat_Fat", "Sat_Fat_Per_100Cal"),
        ("Protein", "Protein_Per_100Cal"),
    ]:
        combined[dst_col] = 0.0
        combined.loc[pos_cal, dst_col] = (
            (combined.loc[pos_cal, src_col] / combined.loc[pos_cal, "Calories"]) * 100.0
        ).round(2)

    combined["Sugar_Cal_Share"] = 0.0
    combined.loc[pos_cal, "Sugar_Cal_Share"] = (
        ((combined.loc[pos_cal, "Sugars"] * 4.0) / combined.loc[pos_cal, "Calories"]) * 100.0
    ).clip(upper=100.0).round(1)

    combined["Is_High_Risk"] = (combined["Sugars"] >= 25.0) | (combined["Sodium"] >= 1150.0)
    combined["Bubble_Fat"] = combined["Total_Fat"] + 5.0
    combined["Bubble_Protein"] = combined["Protein"] + 4.0
    combined["Item_Short"] = combined["Item"].apply(lambda s: s if len(s) <= 34 else s[:31] + "...")
    combined["Item_Wrapped"] = combined["Item"].apply(lambda s: wrap_label(s, width=28, max_lines=2))
    combined["Menu_ID"] = combined["Brand"] + " — " + combined["Item"]

    dup_mask = combined["Menu_ID"].duplicated(keep=False)
    if dup_mask.any():
        combined.loc[dup_mask, "Menu_ID"] = (
            combined.loc[dup_mask, "Menu_ID"]
            + " ("
            + combined.loc[dup_mask, "Original_Category"]
            + ")"
        )

    combined["Jitter_Seed"] = combined["Menu_ID"].apply(_deterministic_jitter)
    return combined


df = load_all_data()

_pos_all = df[df["Calories"] > 0]
BASELINE_STATS = {
    "count": len(df),
    "Calories": float(df["Calories"].mean()),
    "Sugars": float(df["Sugars"].mean()),
    "Sugars_Per_100Cal": float(_pos_all["Sugars_Per_100Cal"].mean()) if not _pos_all.empty else 0.0,
    "Sodium": float(df["Sodium"].mean()),
    "Sodium_Per_100Cal": float(_pos_all["Sodium_Per_100Cal"].mean()) if not _pos_all.empty else 0.0,
    "Protein": float(df["Protein"].mean()),
    "Protein_Per_100Cal": float(_pos_all["Protein_Per_100Cal"].mean()) if not _pos_all.empty else 0.0,
    "Sat_Fat": float(df["Sat_Fat"].mean()),
    "High_Risk_Pct": float(df["Is_High_Risk"].mean() * 100.0),
}

ALL_BRANDS = [b for b in ["McDonald's US", "McDonald's India", "Burger King US"] if b in df["Brand"].unique()]
ALL_CATEGORIES = ["All Categories"] + sorted(df["Category"].unique().tolist())
MAX_CAL = int(max(100, (df["Calories"].max() // 50 + 1) * 50))
ALL_MENU_OPTIONS = [
    {
        "label": f"{BRAND_META[row['Brand']]['display']}  |  {row['Item']} ({int(row['Calories'])} kcal)",
        "value": row["Menu_ID"],
    }
    for _, row in df.sort_values(["Brand", "Category", "Item"]).iterrows()
]


def _pick_default_id(keywords, fallback_idx=0):
    for kw in keywords:
        match = df[df["Menu_ID"].str.contains(kw, case=False, na=False)]
        if not match.empty:
            return match.iloc[0]["Menu_ID"]
    return df.iloc[min(fallback_idx, len(df) - 1)]["Menu_ID"]


DEFAULT_DUEL_A = _pick_default_id(
    ["McDonald's US — Big Mac", "McDonald's US — Chocolate Chip Cookie", "McDonald's India — Veg Maharaja Mac"], 0
)
DEFAULT_DUEL_B = _pick_default_id(
    ["Burger King US — Whopper® Sandwich", "Burger King US — Double Whopper"], 1
)
DEFAULT_MEAL = list(dict.fromkeys([
    _pick_default_id(["McDonald's US — Big Mac", "Burger King US — Whopper® Sandwich"], 0),
    _pick_default_id(["McDonald's US — Medium French Fries", "McDonald's India — Medium Fries", "Burger King US — Hash Browns"], 1),
    _pick_default_id(["McDonald's US — Chocolate Chip Cookie", "McDonald's India — Chocolate Oreo Frappe", "McDonald's India — Regular McFlurry"], 2),
]))

# ==============================================================================
# 2. DASH INIT, CUSTOM AESTHETIC CSS & BRAND LOGO / BADGE HELPERS
# ==============================================================================
external_stylesheets = [
    dbc.themes.FLATLY,
    dbc.icons.BOOTSTRAP,
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
]

app = dash.Dash(
    __name__,
    title="Fast Food Nutrition Analytics",
    external_stylesheets=external_stylesheets,
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
server = app.server

app.index_string = """<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                background-color: #F4F6F9;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                color: #2D3748;
                -webkit-font-smoothing: antialiased;
            }
            .hero-header {
                background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 55%, #EEF4F9 100%);
                border-bottom: 1px solid #E2E8F0;
                padding: 1.5rem 0;
                margin-bottom: 1.75rem;
            }
            .navbar-logo-box {
                width: 52px;
                height: 52px;
                border-radius: 14px;
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
                flex-shrink: 0;
            }
            .navbar-logo-box img {
                width: 34px;
                height: 34px;
                object-fit: contain;
            }
            .hero-title {
                color: #1A202C;
                letter-spacing: -0.02em;
                line-height: 1.2;
            }
            .hero-subtitle {
                color: #64748B;
                font-size: 0.9rem;
                max-width: 720px;
            }
            .calm-card {
                background-color: #FFFFFF;
                border: 1px solid rgba(226, 232, 240, 0.85) !important;
                box-shadow: 0 4px 18px rgba(15, 23, 42, 0.035) !important;
                transition: transform 0.2s ease, box-shadow 0.2s ease;
                overflow: visible;
            }
            .kpi-calm-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06) !important;
            }
            .brand-showcase-card {
                transition: transform 0.2s ease, box-shadow 0.2s ease, opacity 0.2s ease, background-color 0.2s ease;
            }
            .brand-showcase-card:hover {
                transform: translateY(-3px);
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.07) !important;
            }
            .kpi-icon-pill {
                width: 32px;
                height: 32px;
                border-radius: 9px;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                font-size: 0.95rem;
                flex-shrink: 0;
            }
            .kpi-value-lg {
                font-size: 1.65rem;
                font-weight: 800;
                color: #1A202C;
                letter-spacing: -0.02em;
                font-variant-numeric: tabular-nums;
            }
            .trend-pill {
                display: inline-flex;
                align-items: center;
                gap: 2px;
                font-size: 0.72rem;
                font-weight: 600;
                padding: 0.2rem 0.55rem;
                border-radius: 999px;
            }
            .trend-good {
                background-color: #F0F7F2;
                color: #3D6B47;
            }
            .trend-bad {
                background-color: #FDF2EF;
                color: #9A4430;
            }
            .trend-neutral {
                background-color: #F1F5F9;
                color: #475569;
            }
            .brand-pill {
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                border: 1px solid transparent;
                border-radius: 999px;
                line-height: 1.2;
            }
            .brand-logo-fallback {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                border-radius: 50%;
                font-size: 0.65rem;
                font-weight: 800;
                flex-shrink: 0;
            }
            .brand-country-badge {
                font-size: 0.68rem !important;
                font-weight: 700 !important;
                padding: 0.16rem 0.45rem !important;
            }
            .active-filters-bar {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0 !important;
            }
            .active-filter-pill {
                display: inline-flex;
                align-items: center;
                gap: 0.35rem;
                font-size: 0.75rem !important;
                font-weight: 600 !important;
                padding: 0.35rem 0.7rem !important;
                border-radius: 999px !important;
                border: 1px solid #E2E8F0;
                background-color: #F8FAFC !important;
            }
            .calm-btn-primary {
                background-color: #385570 !important;
                border-color: #385570 !important;
                color: #FFFFFF !important;
            }
            .calm-btn-primary:hover {
                background-color: #2C4359 !important;
                border-color: #2C4359 !important;
            }
            .calm-btn-ghost {
                background-color: #FFFFFF !important;
                border: 1px solid #CBD5E1 !important;
                color: #334155 !important;
            }
            .calm-btn-ghost:hover {
                background-color: #F8FAFC !important;
                border-color: #94A3B8 !important;
            }
            .calm-btn-reset {
                background-color: #FDF2EF !important;
                border: 1px solid #F0B9AC !important;
                color: #9A4430 !important;
            }
            .calm-btn-reset:hover {
                background-color: #FAE3DD !important;
            }
            .calm-btn-sage {
                background-color: #3D6B47 !important;
                border-color: #3D6B47 !important;
                color: #FFFFFF !important;
            }
            .calm-tabs .nav-tabs {
                border-bottom: 2px solid #E2E8F0;
                gap: 0.5rem;
            }
            .calm-tabs .nav-link {
                border: none !important;
                border-bottom: 2.5px solid transparent !important;
                color: #64748B !important;
                font-weight: 600;
                font-size: 0.88rem;
                padding: 0.7rem 1.1rem;
                margin-bottom: -2px;
                border-radius: 8px 8px 0 0;
                transition: all 0.15s ease;
            }
            .calm-tabs .nav-link:hover {
                color: #1A202C !important;
                background-color: rgba(255, 255, 255, 0.7);
            }
            .calm-tabs .nav-link.active {
                color: #385570 !important;
                background-color: #FFFFFF !important;
                border-bottom: 2.5px solid #385570 !important;
            }
            .filter-section-card {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 1rem;
            }
            .filter-field-label {
                display: flex;
                align-items: center;
                gap: 0.45rem;
                font-size: 0.78rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: #475569;
                margin-bottom: 0.55rem;
            }
            .brand-checklist .form-check {
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding: 0.6rem 0.75rem 0.6rem 2.25rem;
                margin-bottom: 0.5rem;
                transition: border-color 0.15s ease;
            }
            .brand-checklist .form-check:hover {
                border-color: #94A3B8;
            }
            .brand-checklist .form-check-label {
                width: 100%;
                cursor: pointer;
            }
            .info-icon-muted {
                color: #94A3B8;
                font-size: 0.82rem;
                margin-left: 0.35rem;
                cursor: pointer;
            }
            .calm-accordion .accordion-item {
                border: 1px solid #E2E8F0;
                border-radius: 10px !important;
                overflow: hidden;
            }
            .calm-accordion .accordion-button {
                font-weight: 600;
                font-size: 0.85rem;
                color: #334155;
                background-color: #FFFFFF;
            }
            .calm-accordion .accordion-button:not(.collapsed) {
                background-color: #F8FAFC;
                color: #1A202C;
                box-shadow: none;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""

GRAPH_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}


def make_brand_logo(brand_key: str, height: int = 18):
    """Render brand PNG from assets/ with consistent height & object-fit: contain (safe monogram fallback)."""
    meta = BRAND_META[brand_key]
    if brand_key in ("McDonald's US", "McDonald's India"):
        logo_url = app.get_asset_url("mcdonalds_logo.png")
        logo_exists = (BASE_DIR / "assets" / "mcdonalds_logo.png").exists()
    else:
        logo_url = app.get_asset_url("burger_king_logo.png")
        logo_exists = (BASE_DIR / "assets" / "burger_king_logo.png").exists()

    if logo_exists:
        return html.Img(
            src=logo_url,
            alt=f"{meta['brand_name']} logo",
            className="brand-logo-img",
            style={"height": f"{height}px", "width": f"{height}px", "objectFit": "contain"},
        )
    return html.Span(
        meta["monogram"],
        className="brand-logo-fallback",
        style={
            "height": f"{height}px",
            "width": f"{height}px",
            "backgroundColor": meta["color"],
            "color": "#FFFFFF",
        },
    )


def make_brand_badge(brand_key: str, count: int = None, compact: bool = False):
    """Unified brand pill: Logo + Brand Name + Country Flag Badge (🇺🇸 US / 🇮🇳 India) in brand pastel."""
    meta = BRAND_META[brand_key]
    logo_size = 16 if compact else 18
    parts = [
        make_brand_logo(brand_key, height=logo_size),
        html.Span(meta["brand_name"], style={"color": meta["text_color"], "fontWeight": "700"}),
        dbc.Badge(
            meta["country_badge"],
            pill=True,
            color="light",
            text_color="dark",
            className="brand-country-badge",
            style={"backgroundColor": "#FFFFFF", "color": meta["text_color"], "border": f"1px solid {meta['border']}"},
        ),
    ]
    if count is not None:
        parts.append(
            html.Span(f"({count})", style={"fontSize": "0.72rem", "color": meta["text_color"], "opacity": "0.85"})
        )

    return html.Span(
        className="brand-pill",
        style={
            "backgroundColor": meta["tint"],
            "borderColor": meta["border"],
            "padding": "0.2rem 0.55rem" if compact else "0.3rem 0.72rem",
            "fontSize": "0.72rem" if compact else "0.78rem",
        },
        children=parts,
    )


def make_brand_legend_strip(brands=None):
    """Comparison header strip showing logos + US/India badges + pastel color dots for active brands."""
    show_brands = brands if brands else ALL_BRANDS
    return html.Div(
        className="d-flex align-items-center flex-wrap gap-2",
        children=[
            html.Span(
                className="brand-pill",
                style={"backgroundColor": BRAND_META[b]["tint"], "borderColor": BRAND_META[b]["border"], "padding": "0.24rem 0.65rem", "fontSize": "0.74rem"},
                children=[
                    html.Span(
                        style={
                            "width": "8px", "height": "8px", "borderRadius": "50%",
                            "backgroundColor": BRAND_META[b]["color"], "display": "inline-block",
                        }
                    ),
                    make_brand_logo(b, height=16),
                    html.Span(BRAND_META[b]["brand_name"], style={"color": BRAND_META[b]["text_color"], "fontWeight": "700"}),
                    dbc.Badge(
                        BRAND_META[b]["country_badge"],
                        pill=True,
                        color="light",
                        className="brand-country-badge",
                        style={"backgroundColor": "#FFFFFF", "color": BRAND_META[b]["text_color"], "border": f"1px solid {BRAND_META[b]['border']}"},
                    ),
                ],
            )
            for b in show_brands
            if b in BRAND_META
        ],
    )


def build_brand_showcase_section(filtered, active_brands):
    """Aesthetic 3-column brand spotlight strip with prominent logos, regional badges, and quick stats."""
    cards = []
    for b in ALL_BRANDS:
        meta = BRAND_META[b]
        is_active = b in active_brands
        b_df = filtered[filtered["Brand"] == b]
        item_count = len(b_df)
        avg_cal = f"{b_df['Calories'].mean():,.0f} kcal avg" if item_count > 0 else "Filtered out"

        cards.append(
            dbc.Col(
                xs=12, md=4,
                children=html.Div(
                    id={"type": "brand-showcase-card", "index": b},
                    n_clicks=0,
                    title="Click to toggle this menu in your active filters",
                    className="brand-showcase-card shadow-sm rounded-3 p-3 d-flex align-items-center justify-content-between gap-2",
                    style={
                        "backgroundColor": meta["tint"] if is_active else "#FFFFFF",
                        "border": f"1.5px solid {meta['border'] if is_active else '#E2E8F0'}",
                        "borderLeft": f"5px solid {meta['color']}",
                        "opacity": "1.0" if is_active else "0.55",
                        "cursor": "pointer",
                    },
                    children=[
                        html.Div(
                            className="d-flex align-items-center gap-3",
                            children=[
                                html.Div(
                                    className="d-flex align-items-center justify-content-center rounded-3 bg-white shadow-sm",
                                    style={
                                        "width": "50px",
                                        "height": "50px",
                                        "padding": "7px",
                                        "flexShrink": "0",
                                        "border": f"1px solid {meta['border']}",
                                    },
                                    children=make_brand_logo(b, height=34),
                                ),
                                html.Div(
                                    children=[
                                        html.Div(
                                            className="d-flex align-items-center flex-wrap gap-2",
                                            children=[
                                                html.Span(
                                                    meta["brand_name"],
                                                    className="fw-bold",
                                                    style={"fontSize": "1.06rem", "color": PASTEL["title"]},
                                                ),
                                                dbc.Badge(
                                                    meta["country_badge"],
                                                    pill=True,
                                                    color="light",
                                                    className="brand-country-badge",
                                                    style={
                                                        "backgroundColor": "#FFFFFF",
                                                        "color": meta["text_color"],
                                                        "border": f"1px solid {meta['border']}",
                                                    },
                                                ),
                                            ],
                                        ),
                                        html.Div(
                                            f"{item_count} menu items • {avg_cal}",
                                            className="mt-1 fw-medium",
                                            style={"fontSize": "0.78rem", "color": PASTEL["muted"]},
                                        ),
                                    ]
                                ),
                            ],
                        ),
                        html.Span(
                            [html.I(className="bi bi-check-circle-fill me-1"), "Active"] if is_active else "Click to show",
                            style={
                                "fontSize": "0.7rem",
                                "fontWeight": "700",
                                "color": meta["text_color"] if is_active else PASTEL["muted"],
                                "backgroundColor": "#FFFFFF",
                                "padding": "0.24rem 0.62rem",
                                "borderRadius": "999px",
                                "border": f"1px solid {meta['border'] if is_active else '#E2E8F0'}",
                                "whiteSpace": "nowrap",
                            },
                        ),
                    ],
                ),
            )
        )

    return dbc.Row(className="g-3 mb-4", children=cards)


def _render_main_logo():
    if (BASE_DIR / "assets" / "logo.png").exists():
        return html.Div(
            className="navbar-logo-box",
            children=html.Img(src=app.get_asset_url("logo.png"), alt="Dashboard Logo"),
        )
    return html.Div(
        className="navbar-logo-box",
        title="Add assets/logo.png to display your custom logo",
        children=html.I(className="bi bi-heart-pulse", style={"color": PASTEL["blue_text"], "fontSize": "1.45rem"}),
    )


def _sanitize_targets(targets_dict):
    clean = dict(DEFAULT_TARGETS)
    if isinstance(targets_dict, dict):
        for k, default_v in DEFAULT_TARGETS.items():
            raw_v = targets_dict.get(k, default_v)
            try:
                val = float(raw_v)
                if val > 0:
                    clean[k] = val
            except (TypeError, ValueError):
                pass
    return clean


def make_info_tip(tip_id: str, text: str):
    return html.Span(
        children=[
            html.I(id=tip_id, className="bi bi-info-circle info-icon-muted"),
            dbc.Tooltip(text, target=tip_id, placement="top"),
        ]
    )


def make_chart_card(icon_cls, title, subtitle, body_component, info_id=None, info_text=None, right_control=None, accent=None, footer=None):
    icon_color = accent or PASTEL["blue"]
    header_left = html.Div(
        children=[
            html.Div(
                className="d-flex align-items-center flex-wrap gap-2",
                children=[
                    html.I(className=icon_cls, style={"color": icon_color, "fontSize": "1rem"}),
                    html.Span(title, className="fw-bold", style={"fontSize": "0.98rem", "color": PASTEL["title"]}),
                    make_info_tip(info_id, info_text) if info_id and info_text else None,
                ],
            ),
            html.Div(subtitle, className="mt-1", style={"fontSize": "0.8rem", "color": PASTEL["muted"]}) if subtitle else None,
        ]
    )

    children = [
        html.Div(
            className="d-flex justify-content-between align-items-start flex-wrap gap-3 mb-3",
            children=[header_left, right_control] if right_control is not None else [header_left],
        ),
        body_component,
    ]
    if footer is not None:
        children.append(footer)

    return dbc.Card(
        className="calm-card shadow-sm rounded-3 border-0 h-100",
        children=dbc.CardBody(className="p-4", children=children),
    )


def _format_trend_badge(current_val, baseline_val, higher_is_better=False, is_pct_points=False):
    if baseline_val == 0:
        return html.Span("Baseline", className="trend-pill trend-neutral")

    diff = current_val - baseline_val
    pct_diff = diff if is_pct_points else (diff / baseline_val) * 100.0
    if abs(pct_diff) < 1.0:
        return html.Span([html.I(className="bi bi-dash"), "On par w/ catalog"], className="trend-pill trend-neutral")

    is_up = pct_diff > 0
    arrow = "bi bi-arrow-up-short" if is_up else "bi bi-arrow-down-short"
    is_good = (is_up and higher_is_better) or ((not is_up) and (not higher_is_better))
    pill_cls = "trend-pill trend-good" if is_good else "trend-pill trend-bad"
    suffix = " pts" if is_pct_points else "% vs. catalog"
    return html.Span([html.I(className=arrow), f"{abs(pct_diff):.0f}{suffix}"], className=pill_cls)


def build_kpi_columns(filtered, selected_kpis, selected_cat, focus_metric, density_mode, active_brands):
    """Top-row calm KPI cards featuring brand logos & US/India flag distinction."""
    active_keys = [k for k in (selected_kpis or DEFAULT_KPIS) if k in KPI_OPTIONS]
    if not active_keys:
        active_keys = DEFAULT_KPIS

    n = len(active_keys)
    lg_size = 12 if n == 1 else (6 if n == 2 else (4 if n in (3, 5, 6) else 3))

    meta = resolve_metric(focus_metric, density_mode)
    col = meta["col"]
    is_empty = filtered.empty
    pos_df = filtered[filtered["Calories"] > 0] if not is_empty else filtered

    cols = []
    for key in active_keys:
        cfg = KPI_OPTIONS[key]
        title = cfg["label"]
        value_str = "—"
        sub_ui = "Adjust filters to inspect items"
        delta_ui = None
        card_accent = cfg["accent"]

        if key == "count":
            n_items = len(filtered)
            share_pct = (n_items / BASELINE_STATS["count"]) * 100.0 if BASELINE_STATS["count"] else 0.0
            value_str = f"{n_items:,}"
            delta_ui = html.Span([html.I(className="bi bi-pie-chart"), f"{share_pct:.0f}% of catalog"], className="trend-pill trend-neutral")
            sub_ui = html.Div(
                className="d-flex flex-wrap gap-1 mt-1",
                children=[
                    make_brand_badge(b, count=int((filtered["Brand"] == b).sum()), compact=True)
                    for b in active_brands
                    if b in BRAND_META
                ],
            )

        elif key == "calories" and not is_empty:
            val = float(filtered["Calories"].mean())
            value_str = f"{val:,.0f} kcal"
            sub_ui = f"{(val / DEFAULT_TARGETS['Calories'] * 100):.0f}% of 2,000 kcal daily diet"
            delta_ui = _format_trend_badge(val, BASELINE_STATS["Calories"], higher_is_better=False)

        elif key == "sugar" and not is_empty:
            if density_mode == "per100":
                title = "Sugar per 100 kcal"
                val = float(pos_df["Sugars_Per_100Cal"].mean()) if not pos_df.empty else 0.0
                value_str = f"{val:.1f} g"
                sub_ui = "Average sugar density per 100 kcal"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Sugars_Per_100Cal"], higher_is_better=False)
            else:
                val = float(filtered["Sugars"].mean())
                over_50 = int((filtered["Sugars"] >= 50).sum())
                value_str = f"{val:.1f} g"
                sub_ui = f"{(val / DEFAULT_TARGETS['Sugars'] * 100):.0f}% of 50g FDA limit ({over_50} items ≥ 50g)"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Sugars"], higher_is_better=False)

        elif key == "sodium" and not is_empty:
            if density_mode == "per100":
                title = "Sodium per 100 kcal"
                val = float(pos_df["Sodium_Per_100Cal"].mean()) if not pos_df.empty else 0.0
                value_str = f"{val:,.0f} mg"
                sub_ui = "Average sodium density per 100 kcal"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Sodium_Per_100Cal"], higher_is_better=False)
            else:
                val = float(filtered["Sodium"].mean())
                over_lim = int((filtered["Sodium"] >= 2300).sum())
                value_str = f"{val:,.0f} mg"
                sub_ui = f"{(val / DEFAULT_TARGETS['Sodium'] * 100):.0f}% of 2,300mg limit ({over_lim} items ≥ 100%)"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Sodium"], higher_is_better=False)

        elif key == "protein" and not is_empty:
            if density_mode == "per100":
                title = "Protein per 100 kcal"
                val = float(pos_df["Protein_Per_100Cal"].mean()) if not pos_df.empty else 0.0
                value_str = f"{val:.1f} g"
                sub_ui = "Average protein efficiency"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Protein_Per_100Cal"], higher_is_better=True)
            else:
                val = float(filtered["Protein"].mean())
                value_str = f"{val:.1f} g"
                sub_ui = f"{(val / DEFAULT_TARGETS['Protein'] * 100):.0f}% of 50g baseline goal"
                delta_ui = _format_trend_badge(val, BASELINE_STATS["Protein"], higher_is_better=True)

        elif key == "satfat" and not is_empty:
            val = float(filtered["Sat_Fat"].mean())
            value_str = f"{val:.1f} g"
            sub_ui = f"{(val / DEFAULT_TARGETS['Sat_Fat'] * 100):.0f}% of 20g FDA daily limit"
            delta_ui = _format_trend_badge(val, BASELINE_STATS["Sat_Fat"], higher_is_better=False)

        elif key == "high_risk" and not is_empty:
            pct = float(filtered["Is_High_Risk"].mean() * 100.0)
            cnt = int(filtered["Is_High_Risk"].sum())
            value_str = f"{pct:.0f}%"
            sub_ui = f"{cnt:,} items hit ≥50% daily Sugar or Sodium"
            delta_ui = _format_trend_badge(pct, BASELINE_STATS["High_Risk_Pct"], higher_is_better=False, is_pct_points=True)

        elif key == "outlier" and not is_empty:
            title = f"Top {meta['short']} Outlier"
            rank_df = pos_df if meta["is_density"] else filtered
            if not rank_df.empty:
                top_row = rank_df.loc[rank_df[col].idxmax()]
                top_brand = top_row["Brand"]
                card_accent = BRAND_META[top_brand]["color"]
                val_fmt = f"{top_row[col]:,.1f}" if meta["is_density"] and focus_metric != "Sodium" else f"{top_row[col]:,.0f}"
                value_str = f"{val_fmt} {meta['unit']}"
                delta_ui = make_brand_badge(top_brand, compact=True)
                sub_ui = html.Span(top_row["Item"], style={"fontWeight": "600", "color": PASTEL["text"]})

        card = dbc.Card(
            className="calm-card kpi-calm-card shadow-sm rounded-3 border-0 h-100",
            style={"borderTop": f"3px solid {card_accent}"},
            children=dbc.CardBody(
                className="p-3 p-md-4 d-flex flex-column justify-content-between",
                children=[
                    html.Div(
                        className="d-flex align-items-center gap-2",
                        children=[
                            html.Span(
                                html.I(className=cfg["icon"]),
                                className="kpi-icon-pill",
                                style={"backgroundColor": cfg["tint"], "color": cfg["icon_color"]},
                            ),
                            html.Div(
                                children=[
                                    html.Span(
                                        title.upper(),
                                        className="fw-bold",
                                        style={"fontSize": "0.69rem", "letterSpacing": "0.06em", "color": PASTEL["muted"]},
                                    ),
                                    make_info_tip(f"kpi-tip-{key}", cfg["tooltip"]),
                                ]
                            ),
                        ],
                    ),
                    html.Div(
                        className="d-flex align-items-center justify-content-between flex-wrap gap-2 mt-3",
                        children=[html.Div(value_str, className="kpi-value-lg"), delta_ui],
                    ),
                    html.Div(
                        sub_ui,
                        className="mt-2",
                        style={"fontSize": "0.77rem", "color": PASTEL["muted"], "lineHeight": "1.4", "overflowWrap": "break-word"},
                    ),
                ],
            ),
        )
        cols.append(dbc.Col(card, xs=12, sm=6, lg=lg_size))

    return cols


def make_progress_bar(label, value, limit, unit, higher_is_better=False):
    pct = (value / limit) * 100.0 if limit > 0 else 0.0
    capped = min(pct, 100.0)

    if higher_is_better:
        if pct >= 100:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["sage"], PASTEL["sage_tint"], PASTEL["sage_text"], "GOAL MET", "bi bi-check-circle-fill"
        elif pct >= 60:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["sage"], PASTEL["sage_tint"], PASTEL["sage_text"], "SOLID", "bi bi-hand-thumbs-up"
        elif pct >= 30:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["blue"], PASTEL["blue_tint"], PASTEL["blue_text"], "ON TRACK", "bi bi-graph-up-arrow"
        else:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["lavender"], PASTEL["lavender_tint"], PASTEL["lavender_text"], "LOW PROTEIN", "bi bi-dash-circle"
    else:
        if pct >= 100:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["coral"], PASTEL["coral_tint"], PASTEL["coral_text"], "EXCEEDS LIMIT", "bi bi-exclamation-circle"
        elif pct >= 50:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["peach"], PASTEL["peach_tint"], PASTEL["peach_text"], "HIGH SHARE", "bi bi-exclamation-triangle"
        else:
            bar_color, badge_bg, badge_text, status, icon = PASTEL["sage"], PASTEL["sage_tint"], PASTEL["sage_text"], "MODERATE", "bi bi-check-circle"

    return html.Div(
        className="mb-3",
        children=[
            html.Div(
                className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-1",
                children=[
                    html.Span(label, className="fw-semibold", style={"fontSize": "0.82rem", "color": PASTEL["text"]}),
                    html.Div(
                        className="d-flex align-items-center gap-2",
                        children=[
                            html.Span(
                                f"{value:,.1f} / {limit:,.0f} {unit} ({pct:.0f}%)",
                                className="fw-semibold",
                                style={"fontSize": "0.76rem", "color": PASTEL["muted"], "fontVariantNumeric": "tabular-nums"},
                            ),
                            html.Span(
                                [html.I(className=f"{icon} me-1"), status],
                                style={
                                    "fontSize": "0.65rem",
                                    "fontWeight": "700",
                                    "backgroundColor": badge_bg,
                                    "color": badge_text,
                                    "padding": "0.18rem 0.55rem",
                                    "borderRadius": "999px",
                                    "whiteSpace": "nowrap",
                                },
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                style={"width": "100%", "height": "8px", "backgroundColor": "#EDF2F7", "borderRadius": "999px", "overflow": "hidden"},
                children=html.Div(
                    style={"width": f"{capped:.1f}%", "height": "100%", "backgroundColor": bar_color, "borderRadius": "999px", "transition": "width 0.3s ease"}
                ),
            ),
        ],
    )


def build_spotlight_card(row, targets=None):
    lim = _sanitize_targets(targets)
    if row is None:
        return dbc.Card(
            className="calm-card shadow-sm rounded-3 border-0 h-100",
            children=dbc.CardBody(
                className="p-4 d-flex flex-column justify-content-center",
                children=[
                    html.Div(
                        [html.I(className="bi bi-search me-2"), "ITEM INSPECTOR"],
                        className="fw-bold",
                        style={"fontSize": "0.72rem", "color": PASTEL["blue_text"], "letterSpacing": "0.08em"},
                    ),
                    html.H5("Search or click any menu item to inspect", className="fw-bold mt-2 mb-1"),
                    html.P(
                        "Use the Filters drawer to jump straight to an item, or click any bubble or bar to view its FDA Daily Value profile.",
                        className="mb-0",
                        style={"fontSize": "0.84rem", "color": PASTEL["muted"]},
                    ),
                ],
            ),
        )

    brand_key = row["Brand"]
    brand_color = BRAND_META[brand_key]["color"]
    added_sugar_note = f" • Includes {row['Added_Sugars']:.1f}g Added Sugar" if pd.notna(row["Added_Sugars"]) else ""

    return dbc.Card(
        className="calm-card shadow-sm rounded-3 border-0 h-100",
        style={"borderLeft": f"4px solid {brand_color}"},
        children=dbc.CardBody(
            className="p-4",
            children=[
                html.Div(
                    className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3",
                    children=[
                        make_brand_badge(brand_key),
                        html.Span(row["Category"], className="fw-semibold", style={"fontSize": "0.76rem", "color": PASTEL["muted"]}),
                    ],
                ),
                html.H5(row["Item"], className="fw-bold mb-1", style={"lineHeight": "1.3", "color": PASTEL["title"]}),
                html.Div(
                    f"Menu Section: {row['Original_Category']}{added_sugar_note}",
                    className="mb-3",
                    style={"fontSize": "0.78rem", "color": PASTEL["muted"]},
                ),
                dbc.Row(
                    className="g-2 mb-4",
                    children=[
                        dbc.Col(
                            html.Div(
                                className="p-2 px-3 rounded-3",
                                style={"backgroundColor": PASTEL["gold_tint"]},
                                children=[
                                    html.Div([html.I(className="bi bi-fire me-1"), "CALORIES"], className="fw-bold", style={"fontSize": "0.64rem", "color": PASTEL["gold_text"]}),
                                    html.Div(f"{row['Calories']:.0f}", className="fw-bold fs-5", style={"color": PASTEL["title"]}),
                                ],
                            ),
                            xs=4,
                        ),
                        dbc.Col(
                            html.Div(
                                className="p-2 px-3 rounded-3",
                                style={"backgroundColor": PASTEL["coral_tint"]},
                                children=[
                                    html.Div([html.I(className="bi bi-droplet-half me-1"), "SUGARS"], className="fw-bold", style={"fontSize": "0.64rem", "color": PASTEL["coral_text"]}),
                                    html.Div(f"{row['Sugars']:.1f}g", className="fw-bold fs-5", style={"color": PASTEL["coral_text"]}),
                                ],
                            ),
                            xs=4,
                        ),
                        dbc.Col(
                            html.Div(
                                className="p-2 px-3 rounded-3",
                                style={"backgroundColor": PASTEL["sage_tint"]},
                                children=[
                                    html.Div([html.I(className="bi bi-lightning-charge me-1"), "PROTEIN"], className="fw-bold", style={"fontSize": "0.64rem", "color": PASTEL["sage_text"]}),
                                    html.Div(f"{row['Protein']:.1f}g", className="fw-bold fs-5", style={"color": PASTEL["sage_text"]}),
                                ],
                            ),
                            xs=4,
                        ),
                    ],
                ),
                make_progress_bar("Calories", row["Calories"], lim["Calories"], "kcal", higher_is_better=False),
                make_progress_bar("Sugars", row["Sugars"], lim["Sugars"], "g", higher_is_better=False),
                make_progress_bar("Sodium", row["Sodium"], lim["Sodium"], "mg", higher_is_better=False),
                make_progress_bar("Saturated Fat", row["Sat_Fat"], lim["Sat_Fat"], "g", higher_is_better=False),
                html.Div(
                    (
                        f"Per 100 kcal density: {row['Sugars_Per_100Cal']:.1f}g sugar • "
                        f"{row['Sodium_Per_100Cal']:.0f}mg sodium • {row['Protein_Per_100Cal']:.1f}g protein"
                    ),
                    className="fw-medium mt-3 pt-2 border-top",
                    style={"fontSize": "0.75rem", "color": PASTEL["muted"], "borderColor": PASTEL["grid"]},
                ),
            ],
        ),
    )


def build_ag_grid_view(filtered: pd.DataFrame, density_mode: str):
    if filtered.empty:
        return dbc.Card(
            className="calm-card shadow-sm rounded-3 border-0",
            children=dbc.CardBody(
                className="p-5 text-center",
                style={"color": PASTEL["muted"]},
                children="No items match the current filters. Click Reset Filters or open Filters to adjust.",
            ),
        )

    if density_mode == "per100":
        col_defs = [
            {"field": "Brand_Display", "headerName": "Brand & Region", "minWidth": 185},
            {"field": "Category", "headerName": "Menu Category", "minWidth": 165},
            {"field": "Item", "headerName": "Menu Item", "minWidth": 250, "flex": 1.4},
            {"field": "Calories", "headerName": "Calories (kcal)", "type": "numericColumn", "minWidth": 135},
            {"field": "Sugars_Per_100Cal", "headerName": "Sugar per 100 kcal (g)", "type": "numericColumn", "minWidth": 170},
            {"field": "Sodium_Per_100Cal", "headerName": "Sodium per 100 kcal (mg)", "type": "numericColumn", "minWidth": 185},
            {"field": "Total_Fat_Per_100Cal", "headerName": "Fat per 100 kcal (g)", "type": "numericColumn", "minWidth": 155},
            {"field": "Protein_Per_100Cal", "headerName": "Protein per 100 kcal (g)", "type": "numericColumn", "minWidth": 175},
        ]
    else:
        col_defs = [
            {"field": "Brand_Display", "headerName": "Brand & Region", "minWidth": 185},
            {"field": "Category", "headerName": "Menu Category", "minWidth": 165},
            {"field": "Item", "headerName": "Menu Item", "minWidth": 250, "flex": 1.4},
            {"field": "Calories", "headerName": "Calories (kcal)", "type": "numericColumn", "minWidth": 135},
            {
                "field": "Sugars", "headerName": "Sugars (g)", "type": "numericColumn", "minWidth": 120,
                "cellStyle": {
                    "styleConditions": [
                        {"condition": "params.value >= 50", "style": {"backgroundColor": PASTEL["coral_tint"], "color": PASTEL["coral_text"], "fontWeight": "600"}},
                    ]
                },
            },
            {
                "field": "Sodium", "headerName": "Sodium (mg)", "type": "numericColumn", "minWidth": 130,
                "cellStyle": {
                    "styleConditions": [
                        {"condition": "params.value >= 1500", "style": {"backgroundColor": PASTEL["gold_tint"], "color": PASTEL["gold_text"], "fontWeight": "600"}},
                    ]
                },
            },
            {"field": "Total_Fat", "headerName": "Total Fat (g)", "type": "numericColumn", "minWidth": 125},
            {"field": "Sat_Fat", "headerName": "Saturated Fat (g)", "type": "numericColumn", "minWidth": 135},
            {
                "field": "Protein", "headerName": "Protein (g)", "type": "numericColumn", "minWidth": 120,
                "cellStyle": {
                    "styleConditions": [
                        {"condition": "params.value >= 25", "style": {"backgroundColor": PASTEL["sage_tint"], "color": PASTEL["sage_text"], "fontWeight": "600"}},
                    ]
                },
            },
            {"field": "Protein_Per_100Cal", "headerName": "Protein Efficiency", "type": "numericColumn", "minWidth": 155},
        ]

    fields = [c["field"] for c in col_defs]
    grid_df = filtered[fields].copy()
    for f in fields[3:]:
        grid_df[f] = grid_df[f].round(1)

    grid = dag.AgGrid(
        id="nutrition-ag-grid",
        rowData=grid_df.to_dict("records"),
        columnDefs=col_defs,
        defaultColDef={"sortable": True, "filter": True, "resizable": True, "floatingFilter": True},
        dashGridOptions={
            "pagination": True,
            "paginationPageSize": 15,
            "paginationPageSizeSelector": [15, 30, 50, 100],
            "animateRows": True,
        },
        className="ag-theme-alpine",
        style={"height": "540px", "width": "100%"},
    )

    return make_chart_card(
        icon_cls="bi bi-table",
        title=f"Menu Nutrition Data Explorer ({len(filtered):,} items)",
        subtitle="Sort or filter individual columns, or export your current slice as a CSV file.",
        body_component=grid,
        info_id="info-ag-grid",
        info_text="In Per Serving mode, pastel shading flags ≥50g Sugar (terracotta coral), ≥1,500mg Sodium (warm gold), and ≥25g Protein (muted sage).",
        accent=PASTEL["blue"],
        right_control=dbc.Button(
            [html.I(className="bi bi-download me-2"), "Export CSV"],
            id="export-csv-btn",
            size="sm",
            className="calm-btn-primary rounded-2 fw-semibold px-3",
        ),
    )


# ==============================================================================
# 3. SMART "HEALTHIER SWAP" ENGINE (TAB 4)
# ==============================================================================
def _is_condiment_item(row) -> bool:
    orig = str(row["Original_Category"]).lower()
    item = str(row["Item"]).lower()
    if "condiment" in orig:
        return True
    return any(k in item for k in [
        "packet", "sachet", "dipping sauce", "syrup", "chilli sauce",
        "cheese slice", "american cheese (slice)", "piri piri mix",
    ])


def compute_smart_swaps(meal_df: pd.DataFrame, targets: dict):
    lim = _sanitize_targets(targets)
    negative_checks = [
        ("Calories", "Calories", "kcal", 50.0),
        ("Sugars", "Sugars", "g", 5.0),
        ("Sodium", "Sodium", "mg", 120.0),
        ("Sat_Fat", "Saturated Fat", "g", 2.0),
    ]

    offending = []
    for col, label, unit, min_save in negative_checks:
        total_val = float(meal_df[col].sum())
        pct = (total_val / lim[col]) * 100.0 if lim[col] > 0 else 0.0
        if pct > 50.0:
            offending.append((pct, col, label, unit, min_save))

    offending.sort(reverse=True, key=lambda x: x[0])
    if not offending:
        return [], None

    selected_ids = set(meal_df["Menu_ID"].tolist())
    used_remove_ids = set()
    swaps = []

    for pct, col, label, unit, min_save in offending:
        if len(swaps) >= 2:
            break

        for _, bad_row in meal_df.sort_values(col, ascending=False).iterrows():
            if bad_row["Menu_ID"] in used_remove_ids or bad_row[col] <= 0:
                continue

            bad_is_condiment = _is_condiment_item(bad_row)
            pool = df[
                (df["Brand"] == bad_row["Brand"])
                & (df["Category"] == bad_row["Category"])
                & (~df["Menu_ID"].isin(selected_ids))
            ].copy()

            if pool.empty:
                continue

            if not bad_is_condiment:
                non_cond = pool[~pool.apply(_is_condiment_item, axis=1)]
                if not non_cond.empty:
                    pool = non_cond

            pool["Offend_Save"] = bad_row[col] - pool[col]
            pool["Cal_Save"] = bad_row["Calories"] - pool["Calories"]
            pool["Sugar_Save"] = bad_row["Sugars"] - pool["Sugars"]
            pool["Sodium_Save"] = bad_row["Sodium"] - pool["Sodium"]
            pool["SatFat_Save"] = bad_row["Sat_Fat"] - pool["Sat_Fat"]

            valid = pool[
                (pool["Offend_Save"] >= max(min_save, bad_row[col] * 0.25))
                & (pool["Cal_Save"] >= -50.0)
            ]
            if valid.empty:
                continue

            if bad_row["Category"] not in ("Beverages", "Coffee & Shakes"):
                pos_food = valid[valid["Calories"] > 0]
                if not pos_food.empty:
                    valid = pos_food

            valid = valid.copy()
            valid["Score"] = (
                (valid["Offend_Save"] / lim[col]) * 2.0
                + (valid["Cal_Save"].clip(lower=0) / lim["Calories"])
                + (valid["Sodium_Save"].clip(lower=0) / lim["Sodium"]) * 0.5
                + (valid["Sugar_Save"].clip(lower=0) / lim["Sugars"]) * 0.5
            )
            best = valid.sort_values("Score", ascending=False).iloc[0]

            metric_phrases = {
                "Calories": lambda v: f"{v:,.0f} kcal",
                "Sugars": lambda v: f"{v:,.1f} g sugar",
                "Sodium": lambda v: f"{v:,.0f} mg sodium",
                "Sat_Fat": lambda v: f"{v:,.1f} g sat. fat",
            }
            save_values = {
                "Calories": float(best["Cal_Save"]),
                "Sugars": float(best["Sugar_Save"]),
                "Sodium": float(best["Sodium_Save"]),
                "Sat_Fat": float(best["SatFat_Save"]),
            }
            thresholds = {"Calories": 30.0, "Sugars": 4.0, "Sodium": 80.0, "Sat_Fat": 2.0}
            order = [col] + [c for c in ("Calories", "Sugars", "Sodium", "Sat_Fat") if c != col]
            savings_parts = []
            for s_col in order:
                if save_values[s_col] >= thresholds[s_col]:
                    savings_parts.append(metric_phrases[s_col](save_values[s_col]))
                if len(savings_parts) >= 2:
                    break

            savings_str = " and ".join(savings_parts) if savings_parts else f"{best['Offend_Save']:,.1f} {unit}"
            swaps.append({
                "trigger_metric": label,
                "trigger_pct": pct,
                "brand": bad_row["Brand"],
                "category": bad_row["Category"],
                "remove_id": bad_row["Menu_ID"],
                "remove_name": bad_row["Item"],
                "add_id": best["Menu_ID"],
                "add_name": best["Item"],
                "savings_text": savings_str,
            })
            used_remove_ids.add(bad_row["Menu_ID"])
            break

    top_swap = {"remove": swaps[0]["remove_id"], "add": swaps[0]["add_id"]} if swaps else None
    return swaps, top_swap


# ==============================================================================
# 4. CALM PASTEL PLOTLY FIGURE BUILDERS (CONSISTENT BRAND COLORS & FLAG LABELS)
# ==============================================================================
def _apply_calm_layout(fig, margin=None, **kwargs):
    base = dict(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, color=PASTEL["text"], size=11),
        margin=margin or dict(t=28, l=14, r=14, b=20),
    )
    base.update(kwargs)
    fig.update_layout(**base)
    return fig


def make_empty_fig(message="No items match the current filters. Click Reset Filters or open Filters to adjust."):
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
        font=dict(size=13, color=PASTEL["muted"], family=FONT_FAMILY),
    )
    return _apply_calm_layout(
        fig,
        margin=dict(t=20, l=20, r=20, b=20),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
    )


def _prepare_treemap_df(cal_filtered: pd.DataFrame, color_col: str, top_n: int = 10) -> pd.DataFrame:
    pos = cal_filtered[cal_filtered["Calories"] > 0].copy()
    if pos.empty:
        return pos

    cols = list(dict.fromkeys(["Brand_Display", "Category", "Item", "Calories", "Sugars", "Sodium", "Protein", "Total_Fat", color_col]))
    grouped_rows = []
    for (brand_disp, cat), grp in pos.groupby(["Brand_Display", "Category"], sort=False):
        grp_sorted = grp.sort_values("Calories", ascending=False)
        grouped_rows.append(grp_sorted.head(top_n)[cols].copy())

        rest = grp_sorted.iloc[top_n:]
        if not rest.empty:
            grouped_rows.append(pd.DataFrame([{
                "Brand_Display": brand_disp,
                "Category": cat,
                "Item": f"Other ({len(rest)} smaller items)",
                "Calories": rest["Calories"].sum(),
                "Sugars": rest["Sugars"].mean(),
                "Sodium": rest["Sodium"].mean(),
                "Protein": rest["Protein"].mean(),
                "Total_Fat": rest["Total_Fat"].mean(),
                color_col: rest[color_col].mean(),
            }]))

    return pd.concat(grouped_rows, ignore_index=True)


def build_treemap_figure(cal_filtered, selected_cat, focus_metric, density_mode, treemap_mode="overview"):
    meta = resolve_metric(focus_metric, density_mode)
    color_col = meta["col"]

    if selected_cat != "All Categories":
        sub = cal_filtered[cal_filtered["Category"] == selected_cat]
        tree_df = _prepare_treemap_df(sub, color_col, top_n=12)
        maxdepth = 4
    else:
        tree_df = _prepare_treemap_df(cal_filtered, color_col, top_n=10)
        maxdepth = 3 if treemap_mode == "overview" else 4

    if tree_df.empty:
        return make_empty_fig("No items with calories > 0 in this calorie range.")

    fig = px.treemap(
        tree_df,
        path=[px.Constant("All Selected Menus"), "Brand_Display", "Category", "Item"],
        values="Calories",
        color=color_col,
        maxdepth=maxdepth,
        color_continuous_scale=PASTEL_CONTINUOUS,
        hover_data={"Calories": ":.0f", "Sugars": ":.1f", "Sodium": ":.0f", "Protein": ":.1f"},
    )
    fig.update_traces(
        textinfo="label+value",
        textfont=dict(size=12, family=FONT_FAMILY, color=PASTEL["title"]),
        marker=dict(line=dict(width=1.6, color="#FFFFFF")),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Calories: %{value:,.0f} kcal<br>"
            f"{meta['short']}: %{{color:.1f}} {meta['unit']}<extra></extra>"
        ),
    )
    return _apply_calm_layout(
        fig,
        margin=dict(t=8, l=4, r=4, b=4),
        coloraxis_colorbar=dict(title=meta["short"], thickness=11),
    )


def build_scatter_figure(filtered, selected_cat, focus_metric, density_mode, zoom_mode="full", highlight_id=None):
    if filtered.empty:
        return make_empty_fig()

    y_key = focus_metric if focus_metric != "Calories" else "Sugars"
    y_meta = resolve_metric(y_key, density_mode)
    y_col = y_meta["col"]

    plot_df = filtered.copy()
    y_span = max(float(plot_df[y_col].max() - plot_df[y_col].min()), 1.0)
    plot_df["Y_Plot"] = (plot_df[y_col] + plot_df["Jitter_Seed"] * (y_span * 0.012)).clip(lower=0.0)

    brand_order = [BRAND_META[b]["display"] for b in ALL_BRANDS]
    fig = px.scatter(
        plot_df,
        x="Calories",
        y="Y_Plot",
        size="Bubble_Fat",
        color="Brand_Display",
        category_orders={"Brand_Display": brand_order},
        color_discrete_map=BRAND_DISPLAY_COLORS,
        hover_name="Item",
        custom_data=["Menu_ID", "Total_Fat", y_col, "Sodium", "Protein", "Category", "Brand_Display"],
        size_max=28,
        labels={"Calories": "Calories (kcal)", "Y_Plot": y_meta["label"]},
    )
    fig.update_traces(
        marker=dict(opacity=0.76, line=dict(width=1.1, color="rgba(255,255,255,0.95)")),
        hovertemplate=(
            "<b>%{hovertext}</b> (%{customdata[6]})<br>"
            "Category: %{customdata[5]}<br>"
            "Calories: %{x:,.0f} kcal<br>"
            f"{y_meta['short']}: %{{customdata[2]:,.1f}} {y_meta['unit']}<br>"
            "Total Fat: %{customdata[1]:.1f}g | Sodium: %{customdata[3]:,.0f}mg | Protein: %{customdata[4]:.1f}g"
            "<extra></extra>"
        ),
    )

    if highlight_id and highlight_id in plot_df["Menu_ID"].values:
        h_row = plot_df[plot_df["Menu_ID"] == highlight_id].iloc[0]
        fig.add_trace(
            go.Scatter(
                x=[h_row["Calories"]],
                y=[h_row["Y_Plot"]],
                mode="markers",
                name="Inspected Item",
                marker=dict(size=22, color="rgba(229, 184, 91, 0.28)", line=dict(width=2.6, color=PASTEL["title"])),
                hoverinfo="skip",
                showlegend=True,
            )
        )

    if y_meta["fda"] is not None and plot_df[y_col].max() >= y_meta["fda"] * 0.6:
        fig.add_hline(
            y=y_meta["fda"],
            line_dash="dash",
            line_color=PASTEL["coral"],
            line_width=1.6,
            annotation_text=f"FDA Daily Limit ({y_meta['fda']:,.0f} {y_meta['unit']})",
            annotation_position="top left",
            annotation_font=dict(color=PASTEL["coral_text"], size=11, family=FONT_FAMILY),
        )

    xaxis_cfg = dict(showgrid=False, zeroline=False, linecolor=PASTEL["grid"])
    yaxis_cfg = dict(showgrid=True, gridcolor=PASTEL["grid"], zeroline=False)
    if zoom_mode == "cluster" and len(plot_df) >= 6:
        x_hi = min(float(plot_df["Calories"].quantile(0.92)) * 1.08, float(plot_df["Calories"].max()) * 1.05)
        if y_key == "Sugars" and density_mode == "serving":
            y_hi = min(36.0, max(float(plot_df[y_col].quantile(0.85)) * 1.15, 18.0))
        else:
            y_hi = max(float(plot_df[y_col].quantile(0.85)) * 1.15, 10.0)
        xaxis_cfg["range"] = [-20, max(x_hi, 200)]
        yaxis_cfg["range"] = [-max(y_hi * 0.05, 1.0), y_hi]

    return _apply_calm_layout(
        fig,
        margin=dict(t=38, l=12, r=12, b=18),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0, title="", font=dict(size=11)),
        xaxis=xaxis_cfg,
        yaxis=yaxis_cfg,
    )


def build_bar_figure(filtered, selected_cat, focus_metric, density_mode):
    if filtered.empty:
        return make_empty_fig()

    meta = resolve_metric(focus_metric, density_mode)
    col = meta["col"]

    rank_df = filtered[filtered["Calories"] > 0] if meta["is_density"] else filtered
    if rank_df.empty:
        return make_empty_fig("No items with calories > 0 to compute Per-100-kcal density.")

    top_12 = rank_df.nlargest(12, col).sort_values(col, ascending=True).copy()
    dup_y = top_12["Item_Wrapped"].duplicated(keep=False)
    if dup_y.any():
        top_12.loc[dup_y, "Item_Wrapped"] = (
            top_12.loc[dup_y, "Item_Wrapped"]
            + " ("
            + top_12.loc[dup_y, "Brand"].map(lambda b: BRAND_META[b]["short_display"])
            + ")"
        )

    brand_order = [BRAND_META[b]["display"] for b in ALL_BRANDS]
    fig = px.bar(
        top_12,
        x=col,
        y="Item_Wrapped",
        orientation="h",
        color="Brand_Display",
        category_orders={"Brand_Display": brand_order},
        color_discrete_map=BRAND_DISPLAY_COLORS,
        hover_name="Item",
        custom_data=["Menu_ID", "Calories", "Sugars", "Sodium", "Protein", "Brand_Display"],
        text=col,
        labels={col: meta["label"], "Item_Wrapped": ""},
    )
    fmt = " %{text:,.1f}" if meta["is_density"] and focus_metric != "Sodium" else " %{text:,.0f}"
    fig.update_traces(
        texttemplate=fmt + f" {meta['unit']}",
        textposition="outside",
        cliponaxis=False,
        marker_line_width=0,
        hovertemplate=(
            "<b>%{hovertext}</b> (%{customdata[5]})<br>"
            f"{meta['short']}: %{{x:,.1f}} {meta['unit']}<br>"
            "Calories: %{customdata[1]:,.0f} kcal | Sugar: %{customdata[2]:.1f}g | Sodium: %{customdata[3]:,.0f}mg"
            "<extra></extra>"
        ),
    )
    max_val = float(top_12[col].max()) if not top_12.empty else 10.0
    return _apply_calm_layout(
        fig,
        margin=dict(t=36, l=210, r=92, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, title=""),
        xaxis=dict(range=[0, max(max_val * 1.24, 5)], showgrid=True, gridcolor=PASTEL["grid"], zeroline=False),
        yaxis=dict(categoryorder="total ascending", automargin=True, showgrid=False, tickfont=dict(size=11)),
    )


def build_sugar_breakdown_figure(cal_filtered, density_mode="serving", breakdown_mode="carbs"):
    basis_lbl = "per 100 kcal" if density_mode == "per100" else "per Serving"

    if breakdown_mode == "india_added":
        title_txt = f"Added vs. Natural Sugars ({basis_lbl})"
        sub_txt = "Exclusive to India_Menu.csv, which breaks out Added Sugars from natural milk and fruit sugars."
        india_df = df[(df["Brand"] == "McDonald's India") & (df["Added_Sugars"].notna()) & (df["Sugars"] > 0)].copy()
        if india_df.empty:
            return make_empty_fig("Load India_Menu.csv to view the Added vs. Natural Sugar breakdown."), title_txt, sub_txt

        india_df["Natural_Sugars"] = (india_df["Sugars"] - india_df["Added_Sugars"]).clip(lower=0.0)
        if density_mode == "per100":
            india_df = india_df[india_df["Calories"] > 0].copy()
            india_df["Plot_Primary"] = (india_df["Added_Sugars"] / india_df["Calories"]) * 100.0
            india_df["Plot_Secondary"] = (india_df["Natural_Sugars"] / india_df["Calories"]) * 100.0
            india_df["Plot_Rank"] = india_df["Sugars_Per_100Cal"]
            x_title, unit_lbl = "Sugars per 100 kcal (g)", "g / 100 kcal"
        else:
            india_df["Plot_Primary"] = india_df["Added_Sugars"]
            india_df["Plot_Secondary"] = india_df["Natural_Sugars"]
            india_df["Plot_Rank"] = india_df["Sugars"]
            x_title, unit_lbl = "Total Sugars (g)", "g"

        top_df = india_df.nlargest(12, "Plot_Rank").sort_values("Plot_Rank", ascending=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=top_df["Item_Wrapped"], x=top_df["Plot_Primary"], name="Added Sugars",
            orientation="h", marker_color=PASTEL["coral"],
            hovertemplate=f"<b>%{{y}}</b><br>Added Sugars: %{{x:.1f}} {unit_lbl}<extra></extra>",
        ))
        fig.add_trace(go.Bar(
            y=top_df["Item_Wrapped"], x=top_df["Plot_Secondary"], name="Natural Sugars (Milk/Fruit)",
            orientation="h", marker_color=PASTEL["sage"],
            hovertemplate=f"<b>%{{y}}</b><br>Natural Sugars: %{{x:.1f}} {unit_lbl}<extra></extra>",
        ))
        return _apply_calm_layout(
            fig,
            margin=dict(t=36, l=175, r=16, b=38),
            barmode="stack",
            xaxis_title=x_title,
            legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0),
            xaxis=dict(showgrid=True, gridcolor=PASTEL["grid"], zeroline=False),
            yaxis=dict(automargin=True, showgrid=False),
        ), title_txt, sub_txt

    work = cal_filtered[cal_filtered["Sugars"] > 0].copy()
    if density_mode == "per100":
        work = work[work["Calories"] > 0].copy()
    if work.empty:
        return (
            make_empty_fig("No items with sugar > 0 match the current brand & calorie filters."),
            f"All Brands: Sugars vs. Other Carbohydrates ({basis_lbl})",
            "No items with sugar > 0 match the current filters.",
        )

    work["Other_Carbs"] = (work["Carbs"] - work["Sugars"]).clip(lower=0.0)
    work["Total_Carb_Safe"] = work["Sugars"] + work["Other_Carbs"]
    work["Sugar_Pct_Carbs"] = work.apply(
        lambda r: (r["Sugars"] / r["Total_Carb_Safe"] * 100.0) if r["Total_Carb_Safe"] > 0 else 0.0,
        axis=1,
    )

    if density_mode == "per100":
        work["Plot_Sugar"] = (work["Sugars"] / work["Calories"]) * 100.0
        work["Plot_Other"] = (work["Other_Carbs"] / work["Calories"]) * 100.0
        work["Plot_Rank"] = work["Plot_Sugar"]
        x_title, unit_lbl = "Carbohydrates per 100 kcal (g)", "g / 100 kcal"
    else:
        work["Plot_Sugar"] = work["Sugars"]
        work["Plot_Other"] = work["Other_Carbs"]
        work["Plot_Rank"] = work["Sugars"]
        x_title, unit_lbl = "Total Carbohydrates (g) — Sugars vs. Starches & Fiber", "g"

    top_df = work.nlargest(12, "Plot_Rank").sort_values("Plot_Rank", ascending=True).copy()
    brand_counts = top_df["Brand_Display"].value_counts()
    if len(brand_counts) == 1:
        sole_brand = brand_counts.index[0]
        title_txt = f"Sugars vs. Other Carbs — Top {len(top_df)} Sweetest ({basis_lbl})"
        sub_txt = f"All {len(top_df)} items shown are from {sole_brand} — hover any bar for full carb details."
    else:
        breakdown_str = ", ".join(f"{cnt} {b}" for b, cnt in brand_counts.items())
        title_txt = f"All Brands: Sugars vs. Other Carbs ({basis_lbl})"
        sub_txt = f"Top {len(top_df)} sweetest items ({breakdown_str}) — hover any bar for details."

    top_df["Bar_Label"] = top_df["Item_Wrapped"]
    dup_y = top_df["Bar_Label"].duplicated(keep=False)
    if dup_y.any():
        top_df.loc[dup_y, "Bar_Label"] = (
            top_df.loc[dup_y, "Bar_Label"]
            + " ("
            + top_df.loc[dup_y, "Brand"].map(lambda b: BRAND_META[b]["short_display"])
            + ")"
        )

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=top_df["Bar_Label"], x=top_df["Plot_Sugar"], name="Sugars",
        orientation="h", marker_color=PASTEL["coral"],
        customdata=top_df[["Item", "Brand_Display", "Sugar_Pct_Carbs", "Calories"]].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
            f"Sugars: %{{x:.1f}} {unit_lbl} (%{{customdata[2]:.0f}}% of total carbs)<br>"
            "Calories: %{customdata[3]:,.0f} kcal<extra></extra>"
        ),
    ))
    fig.add_trace(go.Bar(
        y=top_df["Bar_Label"], x=top_df["Plot_Other"], name="Other Carbs (Starches & Fiber)",
        orientation="h", marker_color=PASTEL["gold"],
        customdata=top_df[["Item", "Brand_Display", "Sugar_Pct_Carbs", "Calories"]].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
            f"Other Carbs: %{{x:.1f}} {unit_lbl}<br>"
            "Calories: %{customdata[3]:,.0f} kcal<extra></extra>"
        ),
    ))
    return _apply_calm_layout(
        fig,
        margin=dict(t=36, l=185, r=16, b=40),
        barmode="stack",
        xaxis_title=x_title,
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0),
        xaxis=dict(showgrid=True, gridcolor=PASTEL["grid"], zeroline=False),
        yaxis=dict(automargin=True, showgrid=False, categoryorder="array", categoryarray=top_df["Bar_Label"].tolist()),
    ), title_txt, sub_txt


def build_tab2_figures(cal_filtered, focus_metric, density_mode, breakdown_mode="carbs"):
    meta = resolve_metric(focus_metric, density_mode)
    col = meta["col"]
    if cal_filtered.empty:
        return make_empty_fig(), make_empty_fig(), make_empty_fig(), "Sugars vs. Other Carbs", "No items match current filters."

    work_df = cal_filtered[cal_filtered["Calories"] > 0] if meta["is_density"] else cal_filtered
    if work_df.empty:
        return make_empty_fig(), make_empty_fig(), make_empty_fig(), "Sugars vs. Other Carbs", "No items match current filters."

    brand_order = [BRAND_META[b]["display"] for b in ALL_BRANDS if BRAND_META[b]["display"] in work_df["Brand_Display"].unique()]
    pivot = work_df.pivot_table(index="Brand_Display", columns="Category", values=col, aggfunc="mean").reindex(brand_order)
    if pivot.empty:
        heat_fig = make_empty_fig()
    else:
        z_vals = pivot.values
        text_vals = [[f"<b>{v:,.1f}</b>" if pd.notna(v) else "—" for v in row] for row in z_vals]
        heat_fig = go.Figure(
            data=go.Heatmap(
                z=z_vals, x=pivot.columns.tolist(), y=pivot.index.tolist(),
                text=text_vals, texttemplate="%{text}",
                textfont=dict(size=12, family=FONT_FAMILY),
                colorscale=PASTEL_CONTINUOUS,
                hoverongaps=False,
                hovertemplate=f"<b>%{{y}}</b> — %{{x}}<br>Average {meta['short']}: %{{z:,.1f}} {meta['unit']}<extra></extra>",
                colorbar=dict(title=meta["unit"], thickness=11, len=0.88),
            )
        )
        _apply_calm_layout(
            heat_fig,
            margin=dict(t=14, l=16, r=24, b=68),
            height=340,
            xaxis=dict(showgrid=False, automargin=True, tickangle=-15, tickfont=dict(size=11)),
            yaxis=dict(showgrid=False, automargin=True, autorange="reversed", tickfont=dict(size=12)),
        )

    box_fig = px.box(
        work_df, x="Category", y=col, color="Brand_Display",
        category_orders={"Brand_Display": [BRAND_META[b]["display"] for b in ALL_BRANDS]},
        color_discrete_map=BRAND_DISPLAY_COLORS,
        points="outliers", hover_name="Item",
        labels={"Category": "", col: meta["label"]},
    )
    _apply_calm_layout(
        box_fig,
        margin=dict(t=42, l=12, r=12, b=86),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="right", x=1.0, title=""),
        xaxis=dict(tickangle=-25, automargin=True, showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=PASTEL["grid"], zeroline=False),
    )

    sugar_fig, sugar_title, sugar_sub = build_sugar_breakdown_figure(cal_filtered, density_mode, breakdown_mode)
    return heat_fig, box_fig, sugar_fig, sugar_title, sugar_sub


CUBE_CAMERAS = {
    "iso": dict(eye=dict(x=1.65, y=-1.65, z=0.88), up=dict(x=0, y=0, z=1)),
    "walls": dict(eye=dict(x=2.35, y=0.05, z=0.22), up=dict(x=0, y=0, z=1)),
    "cal_sod": dict(eye=dict(x=0.05, y=-2.35, z=0.22), up=dict(x=0, y=0, z=1)),
}


def build_3d_insight_strip(filtered):
    if filtered.empty:
        return html.Div()

    sweet_wall = filtered[(filtered["Sugars"] >= 30) & (filtered["Sodium"] < 600)]
    salty_tower = filtered[(filtered["Sodium"] >= 1000) & (filtered["Sugars"] < 20)]
    double_danger = filtered[(filtered["Sugars"] >= 20) & (filtered["Sodium"] >= 800)].sort_values(
        ["Sodium", "Sugars"], ascending=False
    )

    if not double_danger.empty:
        top_dd = double_danger.iloc[0]
        dd_text = f"{len(double_danger)} items (Top: {top_dd['Item']} — {top_dd['Sugars']:.0f}g sugar, {top_dd['Sodium']:,.0f}mg Na)"
    else:
        dd_text = "0 items in current filter"

    return dbc.Row(
        className="g-2 mt-3 p-3 rounded-3",
        style={"backgroundColor": "#F8F9FA", "fontSize": "0.75rem"},
        children=[
            dbc.Col(
                [
                    html.Div([html.I(className="bi bi-cup-straw me-1"), "SWEET CLUSTER (≥30g SUGAR)"], className="fw-bold", style={"color": PASTEL["coral_text"]}),
                    html.Div(f"{len(sweet_wall)} drinks & desserts (low sodium)", className="fw-medium mt-1", style={"color": PASTEL["text"]}),
                ],
                md=4,
            ),
            dbc.Col(
                [
                    html.Div([html.I(className="bi bi-exclamation-diamond me-1"), "SAVORY CLUSTER (≥1,000mg Na)"], className="fw-bold", style={"color": PASTEL["blue_text"]}),
                    html.Div(f"{len(salty_tower)} savory mains (low sugar)", className="fw-medium mt-1", style={"color": PASTEL["text"]}),
                ],
                md=4,
            ),
            dbc.Col(
                [
                    html.Div([html.I(className="bi bi-intersect me-1"), "SWEET + SALTY OVERLAP"], className="fw-bold", style={"color": PASTEL["gold_text"]}),
                    html.Div(dd_text, className="fw-medium mt-1", style={"color": PASTEL["text"]}),
                ],
                md=4,
            ),
        ],
    )


def build_3d_figure(filtered, selected_cat, density_mode="serving", camera_key="iso"):
    if filtered.empty:
        return make_empty_fig()

    work_df = filtered[filtered["Calories"] > 0] if density_mode == "per100" else filtered
    if work_df.empty:
        return make_empty_fig()

    y_col = "Sugars_Per_100Cal" if density_mode == "per100" else "Sugars"
    z_col = "Sodium_Per_100Cal" if density_mode == "per100" else "Sodium"
    y_lbl = "Sugars / 100 kcal (g)" if density_mode == "per100" else "Sugars (g)"
    z_lbl = "Sodium / 100 kcal (mg)" if density_mode == "per100" else "Sodium (mg)"

    brand_order = [BRAND_META[b]["display"] for b in ALL_BRANDS]
    fig = px.scatter_3d(
        work_df, x="Calories", y=y_col, z=z_col,
        color="Brand_Display", category_orders={"Brand_Display": brand_order},
        color_discrete_map=BRAND_DISPLAY_COLORS,
        size="Bubble_Protein", size_max=20, hover_name="Item",
        custom_data=["Category", "Protein", "Total_Fat", "Brand_Display"],
        labels={"Calories": "Calories (kcal)", y_col: y_lbl, z_col: z_lbl},
    )
    fig.update_traces(
        marker=dict(opacity=0.82, line=dict(width=0.8, color="rgba(255,255,255,0.9)")),
        hovertemplate=(
            "<b>%{hovertext}</b> (%{customdata[3]})<br>"
            "Category: %{customdata[0]}<br>"
            "Calories: %{x:,.0f} kcal<br>"
            f"{y_lbl}: %{{y:,.1f}}<br>"
            f"{z_lbl}: %{{z:,.0f}}<br>"
            "Protein: %{customdata[1]:.1f}g | Fat: %{customdata[2]:.1f}g"
            "<extra></extra>"
        ),
    )

    if density_mode == "serving":
        x_max = max(float(work_df["Calories"].max()) * 1.05, 600.0)
        y_max = max(float(work_df[y_col].max()) * 1.05, 60.0)
        z_max = max(float(work_df[z_col].max()) * 1.05, 2400.0)

        fig.add_trace(go.Scatter3d(
            x=[0, x_max], y=[50, 50], z=[0, 0], mode="lines",
            name="FDA 50g Sugar", line=dict(color=PASTEL["coral"], width=3, dash="dash"), hoverinfo="skip",
        ))
        fig.add_trace(go.Scatter3d(
            x=[0, x_max], y=[0, 0], z=[2300, 2300], mode="lines",
            name="FDA 2,300mg Na", line=dict(color=PASTEL["blue"], width=3, dash="dash"), hoverinfo="skip",
        ))
        scene_ranges = dict(xaxis_range=[0, x_max], yaxis_range=[0, y_max], zaxis_range=[0, z_max])
    else:
        scene_ranges = {}

    return _apply_calm_layout(
        fig,
        margin=dict(t=42, l=0, r=0, b=4),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, title="", font=dict(size=11)),
        scene=dict(
            aspectmode="cube",
            camera=CUBE_CAMERAS.get(camera_key, CUBE_CAMERAS["iso"]),
            xaxis=dict(title=dict(text="Calories (kcal)", font=dict(size=11)), backgroundcolor="#F8F9FA", gridcolor="#E2E8F0", showbackground=True, **({"range": scene_ranges["xaxis_range"]} if scene_ranges else {})),
            yaxis=dict(title=dict(text=y_lbl, font=dict(size=11)), backgroundcolor="#F4F6F8", gridcolor="#E2E8F0", showbackground=True, **({"range": scene_ranges["yaxis_range"]} if scene_ranges else {})),
            zaxis=dict(title=dict(text=z_lbl, font=dict(size=11)), backgroundcolor="#F8F9FA", gridcolor="#E2E8F0", showbackground=True, **({"range": scene_ranges["zaxis_range"]} if scene_ranges else {})),
        ),
    )


def build_duel_radar(item_id_a, item_id_b):
    row_a = df[df["Menu_ID"] == item_id_a]
    row_b = df[df["Menu_ID"] == item_id_b]
    if row_a.empty or row_b.empty:
        return make_empty_fig("Select two menu items to compare."), html.Div()

    a, b = row_a.iloc[0], row_b.iloc[0]
    axes = ["Calories", "Sugars", "Sodium", "Total Fat", "Sat. Fat", "Protein"]
    cols = ["Pct_Daily_Cal", "Pct_Daily_Sugar", "Pct_Daily_Sodium", "Pct_Daily_Fat", "Pct_Daily_SatFat", "Pct_Daily_Protein"]

    vals_a = [round(float(a[c]), 1) for c in cols]
    vals_b = [round(float(b[c]), 1) for c in cols]

    axes_closed = axes + [axes[0]]

    if a["Brand"] != b["Brand"]:
        COLOR_A = BRAND_META[a["Brand"]]["color"]
        TEXT_A = BRAND_META[a["Brand"]]["text_color"]
        TINT_A = BRAND_META[a["Brand"]]["tint"]
        COLOR_B = BRAND_META[b["Brand"]]["color"]
        TEXT_B = BRAND_META[b["Brand"]]["text_color"]
        TINT_B = BRAND_META[b["Brand"]]["tint"]
    else:
        COLOR_A, TEXT_A, TINT_A = PASTEL["coral"], PASTEL["coral_text"], PASTEL["coral_tint"]
        COLOR_B, TEXT_B, TINT_B = PASTEL["blue"], PASTEL["blue_text"], PASTEL["blue_tint"]

    def _hex_to_rgba(hex_c, alpha=0.24):
        h = hex_c.lstrip("#")
        r, g, bl = tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
        return f"rgba({r}, {g}, {bl}, {alpha})"

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals_a + [vals_a[0]], theta=axes_closed, fill="toself",
        name=f"A: {a['Item_Short']} ({BRAND_META[a['Brand']]['flag']})",
        line=dict(color=COLOR_A, width=2.5),
        fillcolor=_hex_to_rgba(COLOR_A, 0.24),
        hovertemplate="%{theta}: %{r:.0f}% of FDA Daily Value<extra></extra>",
    ))
    fig.add_trace(go.Scatterpolar(
        r=vals_b + [vals_b[0]], theta=axes_closed, fill="toself",
        name=f"B: {b['Item_Short']} ({BRAND_META[b['Brand']]['flag']})",
        line=dict(color=COLOR_B, width=2.5),
        fillcolor=_hex_to_rgba(COLOR_B, 0.24),
        hovertemplate="%{theta}: %{r:.0f}% of FDA Daily Value<extra></extra>",
    ))
    fig.add_trace(go.Scatterpolar(
        r=[100] * len(axes_closed), theta=axes_closed, mode="lines",
        name="100% FDA Limit", line=dict(color=PASTEL["muted"], dash="dot", width=1.4), hoverinfo="skip",
    ))

    max_r = max(110.0, max(vals_a + vals_b) * 1.12)
    _apply_calm_layout(
        fig,
        margin=dict(t=22, l=42, r=42, b=52),
        polar=dict(
            bgcolor="#FAFBFC",
            radialaxis=dict(visible=True, range=[0, max_r], ticksuffix="%", gridcolor=PASTEL["grid"]),
            angularaxis=dict(gridcolor=PASTEL["grid"]),
        ),
        legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5),
    )

    wins_a = wins_b = 0

    def _delta_row(label, va, vb, unit, lower_is_better=True):
        nonlocal wins_a, wins_b
        diff = va - vb
        if abs(diff) < 0.1:
            verdict, color, bg = "Tie", PASTEL["muted"], "#F1F5F9"
        else:
            a_won = (diff < 0) == lower_is_better
            if a_won:
                wins_a += 1
                verdict, color, bg = f"Item A ({abs(diff):,.1f}{unit} {'less' if lower_is_better else 'more'})", TEXT_A, TINT_A
            else:
                wins_b += 1
                verdict, color, bg = f"Item B ({abs(diff):,.1f}{unit} {'less' if lower_is_better else 'more'})", TEXT_B, TINT_B

        return html.Div(
            className="d-flex justify-content-between align-items-center py-2 px-2 border-bottom gap-2",
            style={"fontSize": "0.78rem", "borderColor": PASTEL["grid"]},
            children=[
                html.Span(label, className="fw-semibold", style={"minWidth": "66px"}),
                html.Span(f"{va:,.1f}{unit} vs. {vb:,.1f}{unit}", style={"fontVariantNumeric": "tabular-nums", "color": PASTEL["muted"]}),
                html.Span(
                    verdict,
                    style={
                        "fontWeight": "600", "color": color, "backgroundColor": bg,
                        "padding": "0.18rem 0.55rem", "borderRadius": "999px", "fontSize": "0.7rem", "whiteSpace": "nowrap",
                    },
                ),
            ],
        )

    rows = [
        _delta_row("Calories", a["Calories"], b["Calories"], " kcal", lower_is_better=True),
        _delta_row("Sugars", a["Sugars"], b["Sugars"], "g", lower_is_better=True),
        _delta_row("Sodium", a["Sodium"], b["Sodium"], "mg", lower_is_better=True),
        _delta_row("Sat. Fat", a["Sat_Fat"], b["Sat_Fat"], "g", lower_is_better=True),
        _delta_row("Protein", a["Protein"], b["Protein"], "g", lower_is_better=False),
    ]

    if wins_a > wins_b:
        summary_text, summary_color = f"Overall Edge: Item A ({wins_a}–{wins_b})", TEXT_A
    elif wins_b > wins_a:
        summary_text, summary_color = f"Overall Edge: Item B ({wins_b}–{wins_a})", TEXT_B
    else:
        summary_text, summary_color = f"Overall Split: Tied ({wins_a}–{wins_b})", PASTEL["muted"]

    comparison_table = html.Div(
        className="mt-2 p-3 rounded-3",
        style={"backgroundColor": "#F8F9FA"},
        children=[
            html.Div(
                className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-2 px-1",
                children=[
                    html.Div(
                        className="d-flex align-items-center gap-2 flex-wrap",
                        children=[
                            make_brand_badge(a["Brand"], compact=True),
                            html.Span("vs.", className="small fw-bold", style={"color": PASTEL["muted"]}),
                            make_brand_badge(b["Brand"], compact=True),
                        ],
                    ),
                    html.Span(
                        [html.I(className="bi bi-award me-1"), summary_text],
                        className="fw-bold text-uppercase",
                        style={"fontSize": "0.71rem", "color": summary_color, "letterSpacing": "0.04em"},
                    ),
                ],
            ),
            *rows,
        ],
    )
    return fig, comparison_table


def build_meal_outputs(selected_ids, targets=None):
    lim = _sanitize_targets(targets)

    if not selected_ids:
        empty_note = html.Div(
            "Add one or more menu items above to evaluate your custom meal against daily limits.",
            className="p-4 fw-medium",
            style={"color": PASTEL["muted"]},
        )
        return (
            empty_note, html.Div(), {"display": "none"}, None,
            make_empty_fig("Select items to see macro split."),
            make_empty_fig("Select items to see item breakdown."),
        )

    meal_df = df[df["Menu_ID"].isin(selected_ids)].copy()
    if meal_df.empty:
        return html.Div("No items found."), html.Div(), {"display": "none"}, None, make_empty_fig(), make_empty_fig()

    tot_cal = float(meal_df["Calories"].sum())
    tot_sugar = float(meal_df["Sugars"].sum())
    tot_sodium = float(meal_df["Sodium"].sum())
    tot_satfat = float(meal_df["Sat_Fat"].sum())
    tot_fat = float(meal_df["Total_Fat"].sum())
    tot_carbs = float(meal_df["Carbs"].sum())
    tot_protein = float(meal_df["Protein"].sum())

    gauges_panel = html.Div(
        children=[
            html.Div(
                [
                    html.I(className="bi bi-receipt me-2", style={"color": PASTEL["blue"]}),
                    f"Order Summary ({len(meal_df)} item{'s' if len(meal_df) != 1 else ''}) — {tot_cal:,.0f} kcal",
                ],
                className="fw-bold mb-3",
                style={"fontSize": "0.97rem", "color": PASTEL["title"]},
            ),
            make_progress_bar("Total Calories", tot_cal, lim["Calories"], "kcal", higher_is_better=False),
            make_progress_bar("Total Sugars", tot_sugar, lim["Sugars"], "g", higher_is_better=False),
            make_progress_bar("Total Sodium", tot_sodium, lim["Sodium"], "mg", higher_is_better=False),
            make_progress_bar("Saturated Fat", tot_satfat, lim["Sat_Fat"], "g", higher_is_better=False),
            make_progress_bar("Protein Goal", tot_protein, lim["Protein"], "g", higher_is_better=True),
        ]
    )

    swaps, top_swap = compute_smart_swaps(meal_df, lim)
    if swaps:
        swap_items_ui = []
        for idx, sw in enumerate(swaps):
            swap_items_ui.append(
                html.Div(
                    className="py-2 d-flex align-items-center flex-wrap gap-2" + (" border-top" if idx > 0 else ""),
                    style={"fontSize": "0.84rem", "borderColor": "rgba(143, 185, 150, 0.35)"},
                    children=[
                        make_brand_badge(sw["brand"], compact=True),
                        html.Span(
                            f"{sw['trigger_metric'].upper()} AT {sw['trigger_pct']:.0f}%",
                            style={"fontSize": "0.66rem", "fontWeight": "700", "backgroundColor": PASTEL["gold_tint"], "color": PASTEL["gold_text"], "padding": "0.18rem 0.55rem", "borderRadius": "999px"},
                        ),
                        html.Span([
                            "Swap ",
                            html.Strong(sw["remove_name"]),
                            " for ",
                            html.Strong(sw["add_name"], style={"color": PASTEL["sage_text"]}),
                            f" ({sw['category']}) to save ",
                            html.Strong(sw["savings_text"], style={"color": PASTEL["sage_text"]}),
                            ".",
                        ]),
                    ],
                )
            )
        swap_content = html.Div(
            children=[
                html.Div(
                    [html.I(className="bi bi-stars me-1"), "SMART HEALTHIER SWAP SUGGESTIONS"],
                    className="fw-bold mb-1",
                    style={"fontSize": "0.7rem", "color": PASTEL["sage_text"], "letterSpacing": "0.08em"},
                ),
                *swap_items_ui,
            ]
        )
        swap_btn_style = {}
    else:
        swap_content = html.Div(
            className="fw-medium",
            style={"fontSize": "0.84rem", "color": PASTEL["sage_text"]},
            children=[
                html.I(className="bi bi-check-circle me-2"),
                "Balanced order — none of your limit metrics (Calories, Sugars, Sodium, Saturated Fat) exceed 50% of your daily targets.",
            ],
        )
        swap_btn_style = {"display": "none"}

    macro_cals = {
        "Carbohydrates": max(0.0, tot_carbs * 4.0),
        "Total Fat": max(0.0, tot_fat * 9.0),
        "Protein": max(0.0, tot_protein * 4.0),
    }
    donut_fig = px.pie(
        names=list(macro_cals.keys()),
        values=list(macro_cals.values()),
        hole=0.64,
        color_discrete_sequence=[PASTEL["gold"], PASTEL["coral"], PASTEL["sage"]],
    )
    donut_fig.update_traces(
        textinfo="percent+label",
        textposition="outside",
        hovertemplate="<b>%{label}</b><br>%{value:,.0f} kcal (%{percent})<extra></extra>",
    )
    donut_fig.add_annotation(
        text=f"<b>{tot_cal:,.0f}</b><br><span style='font-size:11px;color:#64748B'>kcal total</span>",
        x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
        font=dict(size=22, color=PASTEL["title"], family=FONT_FAMILY),
    )
    _apply_calm_layout(donut_fig, margin=dict(t=18, l=20, r=20, b=18), showlegend=False)

    meal_df["Dyn_Pct_Cal"] = (meal_df["Calories"] / lim["Calories"]) * 100.0
    meal_df["Dyn_Pct_Sugar"] = (meal_df["Sugars"] / lim["Sugars"]) * 100.0
    meal_df["Dyn_Pct_Sodium"] = (meal_df["Sodium"] / lim["Sodium"]) * 100.0
    meal_df["Dyn_Pct_SatFat"] = (meal_df["Sat_Fat"] / lim["Sat_Fat"]) * 100.0

    contrib_df = meal_df.melt(
        id_vars=["Item_Short", "Brand"],
        value_vars=["Dyn_Pct_Cal", "Dyn_Pct_Sugar", "Dyn_Pct_Sodium", "Dyn_Pct_SatFat"],
        var_name="Metric",
        value_name="Pct_Daily",
    )
    contrib_df["Metric"] = contrib_df["Metric"].map({
        "Dyn_Pct_Cal": "% Calories",
        "Dyn_Pct_Sugar": "% Sugars",
        "Dyn_Pct_Sodium": "% Sodium",
        "Dyn_Pct_SatFat": "% Sat. Fat",
    })
    contrib_fig = px.bar(
        contrib_df, x="Metric", y="Pct_Daily", color="Item_Short",
        labels={"Metric": "", "Pct_Daily": "% of Daily Target", "Item_Short": ""},
        color_discrete_sequence=PASTEL_SEQ,
    )
    contrib_fig.add_hline(
        y=100, line_dash="dash", line_color=PASTEL["coral"],
        annotation_text="100% Daily Target", annotation_position="top right",
        annotation_font=dict(color=PASTEL["coral_text"], size=11),
    )
    _apply_calm_layout(
        contrib_fig,
        margin=dict(t=40, l=12, r=12, b=22),
        barmode="stack",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, title=""),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=PASTEL["grid"], ticksuffix="%", zeroline=False),
    )

    return gauges_panel, swap_content, swap_btn_style, top_swap, donut_fig, contrib_fig


# ==============================================================================
# 5. PROMINENT HEADER, READABLE FILTER DRAWER & MAIN LAYOUT
# ==============================================================================

BRAND_CHECKLIST_OPTIONS = [
    {
        "value": b,
        "label": html.Div(
            className="d-flex justify-content-between align-items-center w-100 gap-2",
            children=[
                html.Div(
                    className="d-flex align-items-center gap-2",
                    children=[
                        html.Span(
                            style={
                                "width": "10px", "height": "10px", "borderRadius": "50%",
                                "backgroundColor": BRAND_META[b]["color"], "display": "inline-block", "flexShrink": "0",
                            }
                        ),
                        make_brand_logo(b, height=20),
                        html.Span(BRAND_META[b]["brand_name"], className="fw-semibold", style={"fontSize": "0.86rem", "color": PASTEL["title"]}),
                        dbc.Badge(
                            BRAND_META[b]["country_badge"],
                            pill=True,
                            className="brand-country-badge",
                            style={
                                "backgroundColor": BRAND_META[b]["tint"],
                                "color": BRAND_META[b]["text_color"],
                                "border": f"1px solid {BRAND_META[b]['border']}",
                            },
                        ),
                    ],
                ),
                html.Span(f"{len(df[df['Brand'] == b])} items", className="small fw-medium", style={"color": PASTEL["muted"]}),
            ],
        ),
    }
    for b in ALL_BRANDS
]

filters_offcanvas = dbc.Offcanvas(
    id="filters-offcanvas",
    title=html.Span(
        [html.I(className="bi bi-sliders2 me-2", style={"color": PASTEL["blue"]}), "Filters & Customization"],
        style={"color": PASTEL["title"], "fontWeight": "700", "fontSize": "1.05rem"},
    ),
    is_open=False,
    placement="start",
    scrollable=True,
    backdrop=True,
    style={"width": "440px"},
    children=[
        html.Div(
            className="filter-section-card",
            children=[
                html.Label(
                    [html.I(className="bi bi-search", style={"color": PASTEL["coral_text"]}), "Direct Item Search"],
                    className="filter-field-label",
                ),
                dcc.Dropdown(
                    id="item-search-dropdown",
                    options=ALL_MENU_OPTIONS,
                    value=None,
                    searchable=True,
                    clearable=True,
                    placeholder="Type 'Big Mac', 'Whopper', 'McFlurry'...",
                ),
            ],
        ),
        html.Div(
            className="filter-section-card",
            children=[
                html.Label(
                    [html.I(className="bi bi-shop-window", style={"color": PASTEL["blue"]}), "Brands & Regions"],
                    className="filter-field-label",
                ),
                dbc.Checklist(
                    id="brand-dropdown",
                    options=BRAND_CHECKLIST_OPTIONS,
                    value=ALL_BRANDS,
                    className="brand-checklist",
                ),
            ],
        ),
        html.Div(
            className="filter-section-card",
            children=[
                html.Div(
                    className="mb-3",
                    children=[
                        html.Label(
                            [html.I(className="bi bi-funnel", style={"color": PASTEL["lavender_text"]}), "Unified Menu Category"],
                            className="filter-field-label",
                        ),
                        dcc.Dropdown(
                            id="category-dropdown",
                            options=[{"label": c, "value": c} for c in ALL_CATEGORIES],
                            value="All Categories",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="mb-3",
                    children=[
                        html.Label(
                            [html.I(className="bi bi-bullseye", style={"color": PASTEL["coral_text"]}), "Focus Metric"],
                            className="filter-field-label",
                        ),
                        dcc.Dropdown(
                            id="metric-dropdown",
                            options=[{"label": v["label"], "value": k} for k, v in METRIC_CONFIG.items()],
                            value="Sugars",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    children=[
                        html.Label(
                            [
                                html.I(className="bi bi-speedometer2", style={"color": PASTEL["blue"]}),
                                "Nutrient Basis",
                                make_info_tip("tip-density-drawer", "Per Serving shows raw totals. Per 100 kcal normalizes for serving size to expose hidden sugar or sodium density."),
                            ],
                            className="filter-field-label",
                        ),
                        dbc.RadioItems(
                            id="density-toggle",
                            options=[
                                {"label": "Per Serving", "value": "serving"},
                                {"label": "Per 100 kcal (Density)", "value": "per100"},
                            ],
                            value="serving",
                            inline=True,
                            className="small fw-semibold mt-1",
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            className="filter-section-card",
            children=[
                html.Label(
                    [html.I(className="bi bi-fire", style={"color": PASTEL["gold_text"]}), "Calorie Range (kcal)"],
                    className="filter-field-label mb-3",
                ),
                dcc.RangeSlider(
                    id="calorie-slider",
                    min=0, max=MAX_CAL, step=50, value=[0, MAX_CAL],
                    marks={i: {"label": str(i), "style": {"fontSize": "11px", "color": PASTEL["muted"]}} for i in range(0, MAX_CAL + 1, 500)},
                    tooltip={"placement": "bottom", "always_visible": False},
                ),
            ],
        ),
        html.Div(
            className="filter-section-card",
            children=[
                html.Label(
                    [
                        html.I(className="bi bi-layout-three-columns", style={"color": PASTEL["sage_text"]}),
                        "Customize Top KPI Cards",
                        make_info_tip("tip-kpi-drawer", "Select 3–4 KPI cards to pin at the top of the overview."),
                    ],
                    className="filter-field-label",
                ),
                dcc.Dropdown(
                    id="kpi-selector",
                    options=[{"label": v["label"], "value": k} for k, v in KPI_OPTIONS.items()],
                    value=DEFAULT_KPIS,
                    multi=True,
                    placeholder="Choose KPI cards...",
                ),
            ],
        ),
        html.Div(
            className="filter-section-card mb-0",
            children=[
                html.Label("Quick Exploration Presets", className="filter-field-label"),
                html.Div(
                    className="d-grid gap-2",
                    children=[
                        dbc.Button([html.I(className="bi bi-cookie me-2"), "Desserts & Cookies Trap"], id="preset-desserts", size="sm", className="calm-btn-ghost fw-semibold py-2"),
                        dbc.Button([html.I(className="bi bi-cup-hot me-2"), "Breakfast Battle"], id="preset-breakfast", size="sm", className="calm-btn-ghost fw-semibold py-2"),
                        dbc.Button([html.I(className="bi bi-arrow-counterclockwise me-2"), "Reset All Filters & KPIs"], id="preset-reset", size="sm", className="calm-btn-reset fw-semibold py-2"),
                    ],
                ),
            ],
        ),
    ],
)

hero_header = html.Header(
    className="hero-header shadow-sm",
    children=dbc.Container(
        fluid="xl",
        children=dbc.Row(
            className="align-items-center justify-content-between g-3",
            children=[
                dbc.Col(
                    xs=12, lg=8,
                    children=html.Div(
                        className="d-flex align-items-start gap-3",
                        children=[
                            _render_main_logo(),
                            html.Div(
                                children=[
                                    html.Div(
                                        "CROSS-BRAND & CROSS-BORDER NUTRITION ANALYTICS",
                                        className="fw-bold text-uppercase mb-1",
                                        style={"fontSize": "0.72rem", "letterSpacing": "0.09em", "color": PASTEL["blue_text"]},
                                    ),
                                    html.H1(
                                        "Where Do Hidden Calories, Sugar & Sodium Really Hide?",
                                        className="hero-title fs-2 fw-bold mb-1",
                                    ),
                                    html.P(
                                        "Comparing menu nutrition across McDonald's (US), McDonald's (India), and Burger King (US) to uncover hidden sugar traps, sodium outliers, and healthier swaps.",
                                        className="hero-subtitle mb-2",
                                    ),
                                    make_brand_legend_strip(ALL_BRANDS),
                                ]
                            ),
                        ],
                    ),
                ),
                dbc.Col(
                    xs=12, lg=4,
                    className="d-flex justify-content-lg-end align-items-center flex-wrap gap-2",
                    children=[
                        dbc.ButtonGroup(
                            children=[
                                dbc.Button(
                                    [html.I(className="bi bi-bar-chart-line me-2"), "Visuals"],
                                    id="view-charts-btn",
                                    className="calm-btn-primary fw-semibold px-3 py-2",
                                    style={"fontSize": "0.85rem"},
                                ),
                                dbc.Button(
                                    [html.I(className="bi bi-table me-2"), "View Data"],
                                    id="view-table-btn",
                                    className="calm-btn-ghost fw-semibold px-3 py-2",
                                    style={"fontSize": "0.85rem"},
                                ),
                            ],
                        ),
                        dbc.Button(
                            [html.I(className="bi bi-sliders2 me-2"), "Filters"],
                            id="open-filters-btn",
                            className="calm-btn-ghost fw-semibold rounded-2 px-3 py-2",
                            style={"fontSize": "0.85rem"},
                        ),
                    ],
                ),
            ],
        ),
    ),
)

app.layout = html.Div(
    className="pb-5",
    children=[
        dcc.Store(id="view-mode-store", data="charts"),
        dcc.Store(id="landscape-deepdive-store", data="treemap"),
        dcc.Store(id="selected-item-store", data=DEFAULT_DUEL_A),
        dcc.Store(id="treemap-mode-store", data="overview"),
        dcc.Store(id="scatter-zoom-store", data="full"),
        dcc.Store(id="duel-store", data={"a": DEFAULT_DUEL_A, "b": DEFAULT_DUEL_B}),
        dcc.Store(id="meal-items-store", data=DEFAULT_MEAL),
        dcc.Store(id="daily-targets-store", data=DEFAULT_TARGETS),
        dcc.Store(id="top-swap-store", data=None),
        dcc.Store(id="sugar-breakdown-store", data="carbs"),
        dcc.Store(id="cube-camera-store", data="iso"),
        dcc.Download(id="download-filtered-csv"),

        hero_header,
        filters_offcanvas,

        dbc.Container(
            fluid="xl",
            children=[
                # 0. Aesthetic Brand & Region Showcase Strip (with Logos & Click-to-Filter)
                html.Div(id="brand-showcase-container"),

                # 1. OVERVIEW: Top KPI Summary Cards
                dbc.Row(id="kpi-cards-row", className="g-4 mb-4"),

                # 2. ALWAYS-VISIBLE ACTIVE FILTERS BAR + ONE-CLICK RESET FILTERS
                dbc.Card(
                    className="active-filters-bar shadow-sm rounded-3 border-0 mb-4",
                    children=dbc.CardBody(
                        className="py-3 px-4 d-flex justify-content-between align-items-center flex-wrap gap-3",
                        children=[
                            html.Div(
                                id="active-filter-strip",
                                className="d-flex align-items-center flex-wrap gap-2",
                            ),
                            html.Div(
                                className="d-flex align-items-center gap-2 flex-shrink-0",
                                children=[
                                    dbc.Button(
                                        [html.I(className="bi bi-sliders2 me-1"), "Edit Filters"],
                                        id="open-filters-inline-btn",
                                        size="sm",
                                        className="calm-btn-ghost fw-semibold rounded-2 px-3",
                                    ),
                                    dbc.Button(
                                        [html.I(className="bi bi-arrow-counterclockwise me-1"), "Reset Filters"],
                                        id="inline-reset-filters-btn",
                                        size="sm",
                                        className="calm-btn-reset fw-semibold rounded-2 px-3",
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),

                # 3. DEEP DIVE: Focused Navigation Tabs (Hidden when in View Data mode)
                html.Div(
                    id="tabs-wrapper",
                    className="calm-tabs mb-4",
                    children=dbc.Tabs(
                        id="main-tabs",
                        active_tab="tab-landscape",
                        children=[
                            dbc.Tab(label="Overview & Item Traps", tab_id="tab-landscape", label_class_name="nav-tab-icon bi bi-compass"),
                            dbc.Tab(label="Brand & Border Showdown", tab_id="tab-showdown", label_class_name="nav-tab-icon bi bi-globe-americas"),
                            dbc.Tab(label="3D Macro Explorer & Duel", tab_id="tab-3d-duel", label_class_name="nav-tab-icon bi bi-box"),
                            dbc.Tab(label="Meal Builder (FDA Check)", tab_id="tab-meal", label_class_name="nav-tab-icon bi bi-bag-check"),
                        ],
                    ),
                ),

                # 4. Active Workspace (2-3 Primary Visuals per Tab OR AG Grid)
                html.Div(id="tab-body", className="mb-4"),

                # 5. Collapsed Methodology Accordion
                dbc.Accordion(
                    className="calm-accordion mt-4",
                    start_collapsed=True,
                    children=[
                        dbc.AccordionItem(
                            title="Methodology, FDA Reference Limits & Reading Tips",
                            children=dbc.Row(
                                className="g-4 small",
                                children=[
                                    dbc.Col(
                                        [
                                            html.Div([html.I(className="bi bi-clipboard2-pulse me-2", style={"color": PASTEL["coral"]}), "FDA Daily Baselines"], className="fw-bold mb-1"),
                                            html.Span("Defaults follow a 2,000 kcal diet (50g Sugars, 2,300mg Sodium, 20g Saturated Fat, 50g Protein). Personalize these anytime in Meal Builder.", style={"color": PASTEL["muted"]}),
                                        ],
                                        md=4,
                                    ),
                                    dbc.Col(
                                        [
                                            html.Div([html.I(className="bi bi-speedometer2 me-2", style={"color": PASTEL["blue"]}), "Per Serving vs. Per 100 kcal"], className="fw-bold mb-1"),
                                            html.Span("Open Filters to switch to Per 100 kcal Density mode and surface items with high sugar or sodium concentration regardless of portion size.", style={"color": PASTEL["muted"]}),
                                        ],
                                        md=4,
                                    ),
                                    dbc.Col(
                                        [
                                            html.Div([html.I(className="bi bi-cursor me-2", style={"color": PASTEL["sage"]}), "Interactive Exploration"], className="fw-bold mb-1"),
                                            html.Span("Click any Brand Showcase card, scatter point, or leaderboard bar to filter and inspect items, or switch to View Data for raw numbers.", style={"color": PASTEL["muted"]}),
                                        ],
                                        md=4,
                                    ),
                                ],
                            ),
                        )
                    ],
                ),
            ],
        ),
    ],
)


# ==============================================================================
# 6. INTERACTIVE CALLBACKS
# ==============================================================================

# Click Brand Showcase Card -> Toggle Brand in Filter Checklist
@app.callback(
    Output("brand-dropdown", "value", allow_duplicate=True),
    Input({"type": "brand-showcase-card", "index": ALL}, "n_clicks"),
    State("brand-dropdown", "value"),
    prevent_initial_call=True,
)
def toggle_brand_from_showcase(n_clicks_list, current_brands):
    if not any(n_clicks_list) or not ctx.triggered_id:
        return no_update
    clicked_brand = ctx.triggered_id["index"]
    current = list(current_brands or ALL_BRANDS)
    if clicked_brand in current and len(current) > 1:
        current.remove(clicked_brand)
    elif clicked_brand not in current:
        current.append(clicked_brand)
    else:
        return ALL_BRANDS
    return current


# Open/Close Offcanvas Filter Drawer
@app.callback(
    Output("filters-offcanvas", "is_open"),
    Input("open-filters-btn", "n_clicks"),
    Input("open-filters-inline-btn", "n_clicks"),
    State("filters-offcanvas", "is_open"),
    prevent_initial_call=True,
)
def toggle_offcanvas(n_nav, n_inline, is_open):
    if n_nav or n_inline:
        return not is_open
    return is_open


# View Mode Switcher (Visuals vs. View Data AG Grid)
@app.callback(
    Output("view-mode-store", "data"),
    Input("view-charts-btn", "n_clicks"),
    Input("view-table-btn", "n_clicks"),
    State("view-mode-store", "data"),
    prevent_initial_call=True,
)
def switch_view_mode(n_charts, n_table, current_mode):
    trig = ctx.triggered_id
    if trig == "view-charts-btn":
        return "charts"
    if trig == "view-table-btn":
        return "table"
    return current_mode


@app.callback(
    Output("view-charts-btn", "className"),
    Output("view-table-btn", "className"),
    Output("tabs-wrapper", "style"),
    Input("view-mode-store", "data"),
)
def sync_view_mode_buttons(view_mode):
    if view_mode == "table":
        return "calm-btn-ghost fw-semibold px-3 py-2", "calm-btn-primary fw-semibold px-3 py-2", {"display": "none"}
    return "calm-btn-primary fw-semibold px-3 py-2", "calm-btn-ghost fw-semibold px-3 py-2", {}


# Preset Buttons & One-Click Reset Filters (Both Inline Bar + Drawer)
@app.callback(
    Output("brand-dropdown", "value"),
    Output("category-dropdown", "value"),
    Output("calorie-slider", "value"),
    Output("metric-dropdown", "value"),
    Output("density-toggle", "value"),
    Output("item-search-dropdown", "value"),
    Output("kpi-selector", "value"),
    Input("preset-desserts", "n_clicks"),
    Input("preset-breakfast", "n_clicks"),
    Input("preset-reset", "n_clicks"),
    Input("inline-reset-filters-btn", "n_clicks"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("metric-dropdown", "value"),
    State("density-toggle", "value"),
    State("item-search-dropdown", "value"),
    State("kpi-selector", "value"),
    prevent_initial_call=True,
)
def apply_presets(
    n_desserts, n_breakfast, n_reset, n_inline_reset,
    cur_brands, cur_cat, cur_cal, cur_metric, cur_density, cur_search, cur_kpis,
):
    trig = ctx.triggered_id
    if trig == "preset-desserts":
        return ALL_BRANDS, "Desserts & Cookies", [0, MAX_CAL], "Sugars", "serving", cur_search, cur_kpis
    if trig == "preset-breakfast":
        return ALL_BRANDS, "Breakfast", [0, MAX_CAL], "Calories", "serving", cur_search, cur_kpis
    if trig in ("preset-reset", "inline-reset-filters-btn"):
        return ALL_BRANDS, "All Categories", [0, MAX_CAL], "Sugars", "serving", None, DEFAULT_KPIS
    return cur_brands, cur_cat, cur_cal, cur_metric, cur_density, cur_search, cur_kpis


# Direct Item Search -> Jump straight to Item Inspector (Tab 1) & auto-close Offcanvas
@app.callback(
    Output("selected-item-store", "data"),
    Output("main-tabs", "active_tab"),
    Output("view-mode-store", "data", allow_duplicate=True),
    Output("filters-offcanvas", "is_open", allow_duplicate=True),
    Input("item-search-dropdown", "value"),
    State("selected-item-store", "data"),
    State("main-tabs", "active_tab"),
    State("view-mode-store", "data"),
    prevent_initial_call=True,
)
def handle_direct_search(searched_id, current_id, current_tab, current_view):
    if not searched_id:
        return current_id, no_update, no_update, no_update
    next_tab = "tab-landscape" if current_tab != "tab-landscape" else no_update
    next_view = "charts" if current_view != "charts" else no_update
    return searched_id, next_tab, next_view, False


# Cross-Filtering Callback 1: Treemap Click Filters Brand / Category
@app.callback(
    Output("brand-dropdown", "value", allow_duplicate=True),
    Output("category-dropdown", "value", allow_duplicate=True),
    Input("treemap-chart", "clickData"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    prevent_initial_call=True,
)
def cross_filter_treemap(click_data, cur_brands, cur_cat):
    if not click_data or not click_data.get("points"):
        return cur_brands, cur_cat

    pt = click_data["points"][0]
    raw_label = pt.get("label", "")
    raw_parent = pt.get("parent", "")
    label = BRAND_DISPLAY_TO_KEY.get(raw_label, raw_label)
    parent = BRAND_DISPLAY_TO_KEY.get(raw_parent, raw_parent)

    if label == "All Selected Menus":
        return ALL_BRANDS, "All Categories"
    if label in ALL_BRANDS:
        return [label], "All Categories"
    if label in ALL_CATEGORIES:
        if parent in ALL_BRANDS:
            return [parent], label
        return cur_brands, label
    if parent in ALL_CATEGORIES:
        return cur_brands, parent
    return cur_brands, cur_cat


# Cross-Filtering Callback 2a: Scatter Bubble Click Updates Item Inspector
@app.callback(
    Output("selected-item-store", "data", allow_duplicate=True),
    Input("scatter-chart", "clickData"),
    State("selected-item-store", "data"),
    prevent_initial_call=True,
)
def update_selected_from_scatter(click_data, current_id):
    if click_data and click_data.get("points"):
        cdata = click_data["points"][0].get("customdata")
        if cdata and len(cdata) > 0:
            return cdata[0]
    return current_id


# Cross-Filtering Callback 2b: Top-12 Bar Click Updates Item Inspector
@app.callback(
    Output("selected-item-store", "data", allow_duplicate=True),
    Input("bar-chart", "clickData"),
    State("selected-item-store", "data"),
    prevent_initial_call=True,
)
def update_selected_from_bar(click_data, current_id):
    if click_data and click_data.get("points"):
        cdata = click_data["points"][0].get("customdata")
        if cdata and len(cdata) > 0:
            return cdata[0]
    return current_id


# Live Spotlight Card & Scatter Highlight Refresh
@app.callback(
    Output("spotlight-container", "children"),
    Output("scatter-chart", "figure", allow_duplicate=True),
    Input("selected-item-store", "data"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("metric-dropdown", "value"),
    State("density-toggle", "value"),
    State("scatter-zoom-store", "data"),
    State("daily-targets-store", "data"),
    State("main-tabs", "active_tab"),
    State("view-mode-store", "data"),
    prevent_initial_call=True,
)
def refresh_spotlight_and_highlight(
    menu_id, selected_brands, selected_cat, cal_range, focus_metric,
    density_mode, zoom_mode, targets, active_tab, view_mode,
):
    if active_tab != "tab-landscape" or view_mode != "charts":
        return no_update, no_update
    match = df[df["Menu_ID"] == menu_id]
    row = match.iloc[0] if not match.empty else None
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    scatter_fig = build_scatter_figure(filtered, selected_cat, focus_metric, density_mode, zoom_mode, highlight_id=menu_id)
    return build_spotlight_card(row, targets), scatter_fig


# Tab 1 Deep-Dive Card Switcher (Treemap Landscape vs. Top 12 Leaders)
def _render_landscape_deepdive_body(deepdive_mode, cal_filtered, filtered, selected_cat, focus_metric, density_mode, treemap_mode):
    if deepdive_mode == "top12":
        bar_fig = build_bar_figure(filtered, selected_cat, focus_metric, density_mode)
        return dcc.Graph(id="bar-chart", figure=bar_fig, config=GRAPH_CONFIG, style={"height": "455px"})

    treemap_fig = build_treemap_figure(cal_filtered, selected_cat, focus_metric, density_mode, treemap_mode)
    return html.Div(
        children=[
            html.Div(
                className="d-flex justify-content-end mb-2",
                children=dbc.RadioItems(
                    id="treemap-mode-toggle",
                    options=[
                        {"label": "Brand → Category Overview", "value": "overview"},
                        {"label": "Top 10 Items + Other", "value": "top10"},
                    ],
                    value=treemap_mode or "overview",
                    inline=True,
                    className="small fw-medium",
                ),
            ),
            dcc.Graph(id="treemap-chart", figure=treemap_fig, config=GRAPH_CONFIG, style={"height": "400px"}),
        ]
    )


@app.callback(
    Output("landscape-deepdive-store", "data"),
    Output("landscape-deepdive-body", "children"),
    Input("landscape-deepdive-toggle", "value"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("metric-dropdown", "value"),
    State("density-toggle", "value"),
    State("treemap-mode-store", "data"),
    prevent_initial_call=True,
)
def switch_landscape_deepdive(deepdive_mode, selected_brands, selected_cat, cal_range, focus_metric, density_mode, treemap_mode):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    body = _render_landscape_deepdive_body(deepdive_mode, cal_filtered, filtered, selected_cat, focus_metric, density_mode, treemap_mode)
    return deepdive_mode, body


# Tab 1 Inline Toggle: Treemap Overview vs Top-10+Other
@app.callback(
    Output("treemap-mode-store", "data"),
    Output("treemap-chart", "figure"),
    Input("treemap-mode-toggle", "value"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("metric-dropdown", "value"),
    State("density-toggle", "value"),
    prevent_initial_call=True,
)
def toggle_treemap_mode(mode, selected_brands, selected_cat, cal_range, focus_metric, density_mode):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    return mode, build_treemap_figure(cal_filtered, selected_cat, focus_metric, density_mode, treemap_mode=mode)


# Tab 1 Inline Toggle: Scatter Full Range vs Zoom to Cluster
@app.callback(
    Output("scatter-zoom-store", "data"),
    Output("scatter-chart", "figure"),
    Input("scatter-zoom-toggle", "value"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("metric-dropdown", "value"),
    State("density-toggle", "value"),
    State("selected-item-store", "data"),
    prevent_initial_call=True,
)
def toggle_scatter_zoom(zoom_mode, selected_brands, selected_cat, cal_range, focus_metric, density_mode, stored_item_id):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    return zoom_mode, build_scatter_figure(filtered, selected_cat, focus_metric, density_mode, zoom_mode, highlight_id=stored_item_id)


# AG Grid CSV Export
@app.callback(
    Output("download-filtered-csv", "data"),
    Input("export-csv-btn", "n_clicks"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    prevent_initial_call=True,
)
def export_filtered_csv(n_clicks, selected_brands, selected_cat, cal_range):
    if not n_clicks:
        return no_update
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    export_cols = [
        "Brand", "Country", "Category", "Item", "Calories", "Sugars", "Sodium",
        "Total_Fat", "Sat_Fat", "Carbs", "Protein", "Sugars_Per_100Cal", "Sodium_Per_100Cal", "Protein_Per_100Cal",
    ]
    return dcc.send_data_frame(filtered[export_cols].to_csv, "filtered_fast_food_nutrition.csv", index=False)


# Helper: Build Dynamic Active Filters Bar Pills
def _build_active_filter_pills(brands, selected_cat, cal_range, focus_metric, density_mode, searched_id):
    meta = resolve_metric(focus_metric, density_mode)
    pills = [
        html.Span(
            [html.I(className="bi bi-funnel-fill me-2", style={"color": PASTEL["blue"]}), "Active Filters:"],
            className="fw-bold small me-1",
            style={"color": PASTEL["title"]},
        )
    ]

    if set(brands) == set(ALL_BRANDS):
        pills.append(
            dbc.Badge(
                "Brands: All 3 Menus (🇺🇸 US & 🇮🇳 India)",
                color="light",
                text_color="dark",
                className="active-filter-pill",
            )
        )
    else:
        for b in brands:
            if b in BRAND_META:
                m = BRAND_META[b]
                pills.append(
                    dbc.Badge(
                        [make_brand_logo(b, height=15), f"Brand: {m['display']}"],
                        color="light",
                        className="active-filter-pill",
                        style={"backgroundColor": m["tint"], "color": m["text_color"], "borderColor": m["border"]},
                    )
                )

    cat_narrowed = selected_cat != "All Categories"
    pills.append(
        dbc.Badge(
            f"Category: {selected_cat}",
            color="light",
            className="active-filter-pill",
            style=(
                {"backgroundColor": PASTEL["lavender_tint"], "color": PASTEL["lavender_text"], "borderColor": "#D4CDD9"}
                if cat_narrowed
                else {"color": PASTEL["text"]}
            ),
        )
    )

    cal_narrowed = cal_range[0] > 0 or cal_range[1] < MAX_CAL
    pills.append(
        dbc.Badge(
            f"Calories: {cal_range[0]:,}–{cal_range[1]:,} kcal",
            color="light",
            className="active-filter-pill",
            style=(
                {"backgroundColor": PASTEL["gold_tint"], "color": PASTEL["gold_text"], "borderColor": "#EED49B"}
                if cal_narrowed
                else {"color": PASTEL["text"]}
            ),
        )
    )

    basis_lbl = "Per 100 kcal" if density_mode == "per100" else "Per Serving"
    pills.append(
        dbc.Badge(
            f"Metric: {meta['short']} ({basis_lbl})",
            color="light",
            className="active-filter-pill",
            style=(
                {"backgroundColor": PASTEL["blue_tint"], "color": PASTEL["blue_text"], "borderColor": "#B8CFE2"}
                if density_mode == "per100" or focus_metric != "Sugars"
                else {"color": PASTEL["text"]}
            ),
        )
    )

    if searched_id:
        match = df[df["Menu_ID"] == searched_id]
        if not match.empty:
            s_row = match.iloc[0]
            pills.append(
                dbc.Badge(
                    [html.I(className="bi bi-search"), f"Inspecting: {s_row['Item_Short']}"],
                    color="light",
                    className="active-filter-pill",
                    style={"backgroundColor": PASTEL["coral_tint"], "color": PASTEL["coral_text"], "borderColor": "#F0B9AC"},
                )
            )

    return pills


# Main Shared Callback: Updates Brand Showcase + Top KPI Row + Active Filters Bar + Active Tab / Data Grid
@app.callback(
    Output("brand-showcase-container", "children"),
    Output("kpi-cards-row", "children"),
    Output("active-filter-strip", "children"),
    Output("tab-body", "children"),
    Input("brand-dropdown", "value"),
    Input("category-dropdown", "value"),
    Input("calorie-slider", "value"),
    Input("metric-dropdown", "value"),
    Input("density-toggle", "value"),
    Input("kpi-selector", "value"),
    Input("item-search-dropdown", "value"),
    Input("main-tabs", "active_tab"),
    Input("view-mode-store", "data"),
    State("selected-item-store", "data"),
    State("landscape-deepdive-store", "data"),
    State("treemap-mode-store", "data"),
    State("scatter-zoom-store", "data"),
    State("duel-store", "data"),
    State("meal-items-store", "data"),
    State("daily-targets-store", "data"),
    State("sugar-breakdown-store", "data"),
    State("cube-camera-store", "data"),
)
def update_main_view(
    selected_brands, selected_cat, cal_range, focus_metric, density_mode, selected_kpis,
    searched_id, active_tab, view_mode, stored_item_id, deepdive_mode, treemap_mode,
    scatter_zoom, duel_state, meal_items, daily_targets, sugar_mode, cube_camera,
):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    meta = resolve_metric(focus_metric, density_mode)

    # 0. Brand Showcase Section (with Large Logos & Regional Flag Badges)
    brand_showcase = build_brand_showcase_section(filtered, brands)

    # 1. Top KPI Row
    kpi_cols = build_kpi_columns(filtered, selected_kpis, selected_cat, focus_metric, density_mode, brands)

    # 2. Dynamic Active Filters Bar Pills
    filter_pills = _build_active_filter_pills(brands, selected_cat, cal_range, focus_metric, density_mode, searched_id)

    # 3. Raw Data Grid Mode
    if view_mode == "table":
        return brand_showcase, kpi_cols, filter_pills, build_ag_grid_view(filtered, density_mode)

    # 4. Focused Visual Tabs
    if active_tab == "tab-landscape":
        scatter_fig = build_scatter_figure(filtered, selected_cat, focus_metric, density_mode, scatter_zoom, highlight_id=stored_item_id)
        spot_match = df[df["Menu_ID"] == stored_item_id]
        spot_row = spot_match.iloc[0] if not spot_match.empty else (filtered.iloc[0] if not filtered.empty else None)
        y_meta = resolve_metric(focus_metric if focus_metric != "Calories" else "Sugars", density_mode)
        active_dd = deepdive_mode or "treemap"

        tab_children = html.Div(
            children=[
                dbc.Row(
                    className="g-4 mb-4",
                    children=[
                        dbc.Col(
                            make_chart_card(
                                icon_cls="bi bi-bullseye",
                                title=f"Calories vs. {y_meta['short']} Trade-Off ({selected_cat})",
                                subtitle="Bubble size reflects total fat • Click any point to inspect its FDA Daily Value profile",
                                body_component=dcc.Graph(id="scatter-chart", figure=scatter_fig, config=GRAPH_CONFIG, style={"height": "420px"}),
                                info_id="info-scatter",
                                info_text="Subtle vertical jitter separates overlapping points while hover tooltips display exact un-jittered values.",
                                accent=PASTEL["coral"],
                                right_control=dbc.RadioItems(
                                    id="scatter-zoom-toggle",
                                    options=[
                                        {"label": "Full Range", "value": "full"},
                                        {"label": "Zoom to Cluster", "value": "cluster"},
                                    ],
                                    value=scatter_zoom or "full",
                                    inline=True,
                                    className="small fw-medium",
                                ),
                            ),
                            xs=12, lg=7,
                        ),
                        dbc.Col(
                            html.Div(id="spotlight-container", className="h-100", children=build_spotlight_card(spot_row, daily_targets)),
                            xs=12, lg=5,
                        ),
                    ],
                ),
                dbc.Row(
                    className="g-4",
                    children=dbc.Col(
                        make_chart_card(
                            icon_cls="bi bi-grid-1x2",
                            title=f"Menu Landscape & Top 12 Leaders ({meta['short']})",
                            subtitle="Switch between the interactive category treemap (click tiles to filter) and the top 12 highest items",
                            body_component=html.Div(
                                id="landscape-deepdive-body",
                                children=_render_landscape_deepdive_body(
                                    active_dd, cal_filtered, filtered, selected_cat, focus_metric, density_mode, treemap_mode
                                ),
                            ),
                            info_id="info-deepdive",
                            info_text="In Treemap view, tile size = Calories and warm pastel shading = your Focus Metric. Click any bar in Top 12 Leaders to inspect it above.",
                            accent=PASTEL["blue"],
                            right_control=dbc.RadioItems(
                                id="landscape-deepdive-toggle",
                                options=[
                                    {"label": "Menu Treemap", "value": "treemap"},
                                    {"label": "Top 12 Leaders", "value": "top12"},
                                ],
                                value=active_dd,
                                inline=True,
                                className="small fw-semibold",
                            ),
                        ),
                        xs=12,
                    ),
                ),
            ]
        )

    elif active_tab == "tab-showdown":
        active_sugar_mode = sugar_mode or "carbs"
        heat_fig, box_fig, sugar_fig, sugar_title_txt, sugar_sub_txt = build_tab2_figures(
            cal_filtered, focus_metric, density_mode, active_sugar_mode
        )

        tab_children = html.Div(
            children=[
                dbc.Row(
                    className="g-4 mb-4",
                    children=dbc.Col(
                        make_chart_card(
                            icon_cls="bi bi-grid-3x3-gap",
                            title=f"Cross-Brand & Cross-Border Averages: {meta['label']}",
                            subtitle="Compare mean values across harmonized menu categories (blank '—' means category not in dataset)",
                            body_component=dcc.Graph(id="heatmap-chart", figure=heat_fig, config=GRAPH_CONFIG, style={"height": "340px"}),
                            info_id="info-heatmap",
                            info_text="Each cell shows the average value for that brand and menu category within your active calorie range.",
                            accent=PASTEL["gold"],
                            right_control=make_brand_legend_strip(brands),
                        ),
                        xs=12,
                    ),
                ),
                dbc.Row(
                    className="g-4",
                    children=[
                        dbc.Col(
                            make_chart_card(
                                icon_cls="bi bi-distribute-vertical",
                                title=f"Distribution Across Categories: {meta['short']}",
                                subtitle="Medians, quartiles, and menu outliers by brand & country",
                                body_component=dcc.Graph(id="box-chart", figure=box_fig, config=GRAPH_CONFIG, style={"height": "475px"}),
                                info_id="info-box",
                                info_text="Box bounds display the 25th–75th percentiles; individual points highlight statistical outliers.",
                                accent=PASTEL["blue"],
                            ),
                            xs=12, lg=6,
                        ),
                        dbc.Col(
                            dbc.Card(
                                className="calm-card shadow-sm rounded-3 border-0 h-100",
                                children=dbc.CardBody(
                                    className="p-4",
                                    children=[
                                        html.Div(
                                            className="mb-3",
                                            children=[
                                                html.Div(
                                                    className="d-flex align-items-center flex-wrap gap-2",
                                                    children=[
                                                        html.I(className="bi bi-droplet-half", style={"color": PASTEL["coral"], "fontSize": "1rem"}),
                                                        html.Span(id="sugar-breakdown-title", children=sugar_title_txt, className="fw-bold", style={"fontSize": "0.97rem", "color": PASTEL["title"]}),
                                                        html.Span(
                                                            id="sugar-breakdown-brand-chip",
                                                            children=make_brand_badge("McDonald's India", compact=True) if active_sugar_mode == "india_added" else None,
                                                        ),
                                                        make_info_tip("info-sugar-split", "Compare pure sugars vs. starches/fiber across all brands, or inspect India's explicit Added vs. Natural sugar disclosure."),
                                                    ],
                                                ),
                                                html.Div(id="sugar-breakdown-sub", children=sugar_sub_txt, className="mt-1 mb-2", style={"fontSize": "0.8rem", "color": PASTEL["muted"]}),
                                                dbc.RadioItems(
                                                    id="sugar-breakdown-toggle",
                                                    options=[
                                                        {"label": "All Brands: Sugars vs. Other Carbs", "value": "carbs"},
                                                        {"label": "McDonald's India 🇮🇳: Added vs. Natural Sugar", "value": "india_added"},
                                                    ],
                                                    value=active_sugar_mode,
                                                    inline=True,
                                                    className="small fw-medium",
                                                ),
                                            ],
                                        ),
                                        dcc.Graph(id="sugar-breakdown-chart", figure=sugar_fig, config=GRAPH_CONFIG, style={"height": "425px"}),
                                    ],
                                ),
                            ),
                            xs=12, lg=6,
                        ),
                    ],
                ),
            ]
        )

    elif active_tab == "tab-3d-duel":
        duel_a = (duel_state or {}).get("a", DEFAULT_DUEL_A)
        duel_b = (duel_state or {}).get("b", DEFAULT_DUEL_B)
        active_cam = cube_camera or "iso"
        fig3d = build_3d_figure(filtered, selected_cat, density_mode, camera_key=active_cam)
        radar_fig, duel_table = build_duel_radar(duel_a, duel_b)

        tab_children = dbc.Row(
            className="g-4",
            children=[
                dbc.Col(
                    make_chart_card(
                        icon_cls="bi bi-box",
                        title=f"3D Nutritional Space ({selected_cat})",
                        subtitle="Drag to rotate • Bubble size = Protein • Dashed guides mark FDA Sugar & Sodium limits",
                        body_component=dcc.Graph(id="scatter-3d-chart", figure=fig3d, config=GRAPH_CONFIG, style={"height": "500px"}),
                        info_id="info-3d-cube",
                        info_text="Observe the L-shaped separation: sugary drinks rise along the Sugar axis while savory mains climb the Sodium axis.",
                        accent=PASTEL["blue"],
                        right_control=dbc.RadioItems(
                            id="cube-camera-toggle",
                            options=[
                                {"label": "Balanced 3D", "value": "iso"},
                                {"label": "Sugar vs. Na", "value": "walls"},
                                {"label": "Cal vs. Na", "value": "cal_sod"},
                            ],
                            value=active_cam,
                            inline=True,
                            className="small fw-medium",
                        ),
                        footer=build_3d_insight_strip(filtered),
                    ),
                    xs=12, lg=7,
                ),
                dbc.Col(
                    dbc.Card(
                        className="calm-card shadow-sm rounded-3 border-0 h-100",
                        children=dbc.CardBody(
                            className="p-4",
                            children=[
                                html.Div(
                                    className="d-flex align-items-center gap-2 mb-1",
                                    children=[
                                        html.I(className="bi bi-shield-shaded", style={"color": PASTEL["coral"], "fontSize": "1rem"}),
                                        html.Span("Head-to-Head Item Duel (% of FDA Daily Value)", className="fw-bold", style={"fontSize": "0.97rem", "color": PASTEL["title"]}),
                                        make_info_tip("info-duel", "Lower percentages are better for Calories, Sugars, Sodium, and Sat. Fat; higher is better for Protein."),
                                    ],
                                ),
                                html.Div("Compare any two menu items side by side across brands or borders.", className="mb-3", style={"fontSize": "0.8rem", "color": PASTEL["muted"]}),
                                dbc.Row(
                                    className="g-3 mb-3",
                                    children=[
                                        dbc.Col(
                                            [
                                                html.Label("Contender A", className="fw-bold small mb-1 d-block", style={"color": PASTEL["title"]}),
                                                dcc.Dropdown(id="duel-item-a", options=ALL_MENU_OPTIONS, value=duel_a, clearable=False),
                                            ],
                                            sm=6,
                                        ),
                                        dbc.Col(
                                            [
                                                html.Label("Contender B", className="fw-bold small mb-1 d-block", style={"color": PASTEL["title"]}),
                                                dcc.Dropdown(id="duel-item-b", options=ALL_MENU_OPTIONS, value=duel_b, clearable=False),
                                            ],
                                            sm=6,
                                        ),
                                    ],
                                ),
                                dcc.Graph(id="duel-radar-chart", figure=radar_fig, config=GRAPH_CONFIG, style={"height": "335px"}),
                                html.Div(id="duel-delta-table", children=duel_table),
                            ],
                        ),
                    ),
                    xs=12, lg=5,
                ),
            ],
        )

    else:  # tab-meal
        lim = _sanitize_targets(daily_targets)
        cur_meal = meal_items if meal_items is not None else DEFAULT_MEAL
        gauges_panel, swap_content, swap_btn_style, _, donut_fig, contrib_fig = build_meal_outputs(cur_meal, lim)

        tab_children = html.Div(
            children=[
                dbc.Card(
                    className="calm-card shadow-sm rounded-3 border-0 mb-4",
                    children=dbc.CardBody(
                        className="p-4",
                        children=[
                            html.Div(
                                className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-2",
                                children=[
                                    html.Div(
                                        className="d-flex align-items-center gap-2",
                                        children=[
                                            html.I(className="bi bi-bag-plus", style={"color": PASTEL["sage"], "fontSize": "1rem"}),
                                            html.Span("Build Your Fast-Food Order", className="fw-bold", style={"fontSize": "0.97rem", "color": PASTEL["title"]}),
                                            make_info_tip("info-meal-builder", "Mix and match items across all 3 menus. When a limit metric exceeds 50%, the Smart Swap Engine recommends a healthier alternative."),
                                        ],
                                    ),
                                    make_brand_legend_strip(ALL_BRANDS),
                                ],
                            ),
                            html.Div("Combine items across McDonald's (US), McDonald's (India), and Burger King (US) to audit daily limits.", className="mb-3", style={"fontSize": "0.8rem", "color": PASTEL["muted"]}),
                            dcc.Dropdown(
                                id="meal-selector",
                                options=ALL_MENU_OPTIONS,
                                value=cur_meal,
                                multi=True,
                                placeholder="Search and add burgers, fries, drinks, cookies...",
                            ),
                            dbc.Accordion(
                                className="calm-accordion mt-3",
                                start_collapsed=True,
                                children=[
                                    dbc.AccordionItem(
                                        title="Customize My Daily Targets (Override Default FDA Baselines)",
                                        children=[
                                            html.Div(
                                                className="d-flex flex-wrap gap-2 mb-3",
                                                children=[
                                                    dbc.Button([html.I(className="bi bi-check2-square me-1"), TARGET_PRESETS["fda"]["label"]], id="target-preset-fda", size="sm", className="calm-btn-ghost fw-semibold"),
                                                    dbc.Button([html.I(className="bi bi-feather me-1"), TARGET_PRESETS["lean"]["label"]], id="target-preset-lean", size="sm", className="calm-btn-ghost fw-semibold"),
                                                    dbc.Button([html.I(className="bi bi-lightning-charge me-1"), TARGET_PRESETS["active"]["label"]], id="target-preset-active", size="sm", className="calm-btn-ghost fw-semibold"),
                                                ],
                                            ),
                                            dbc.Row(
                                                className="g-3",
                                                children=[
                                                    dbc.Col([html.Label("Calories (kcal)", className="small fw-semibold mb-1"), dbc.Input(id="target-cal", type="number", min=500, max=6000, step=50, value=int(lim["Calories"]), debounce=True, size="sm")], xs=6, md=True),
                                                    dbc.Col([html.Label("Sugars Limit (g)", className="small fw-semibold mb-1"), dbc.Input(id="target-sugar", type="number", min=10, max=200, step=5, value=int(lim["Sugars"]), debounce=True, size="sm")], xs=6, md=True),
                                                    dbc.Col([html.Label("Sodium Limit (mg)", className="small fw-semibold mb-1"), dbc.Input(id="target-sodium", type="number", min=500, max=5000, step=100, value=int(lim["Sodium"]), debounce=True, size="sm")], xs=6, md=True),
                                                    dbc.Col([html.Label("Saturated Fat (g)", className="small fw-semibold mb-1"), dbc.Input(id="target-satfat", type="number", min=5, max=80, step=1, value=int(lim["Sat_Fat"]), debounce=True, size="sm")], xs=6, md=True),
                                                    dbc.Col([html.Label("Protein Goal (g)", className="small fw-semibold mb-1", style={"color": PASTEL["sage_text"]}), dbc.Input(id="target-protein", type="number", min=20, max=300, step=5, value=int(lim["Protein"]), debounce=True, size="sm")], xs=12, md=True),
                                                ],
                                            ),
                                        ],
                                    )
                                ],
                            ),
                        ],
                    ),
                ),

                dbc.Card(
                    className="shadow-sm rounded-3 border-0 mb-4",
                    style={"backgroundColor": PASTEL["sage_tint"], "borderLeft": f"4px solid {PASTEL['sage']}"},
                    children=dbc.CardBody(
                        className="py-3 px-4 d-flex justify-content-between align-items-center flex-wrap gap-3",
                        children=[
                            html.Div(id="meal-swap-container", className="flex-grow-1", children=swap_content),
                            dbc.Button(
                                [html.I(className="bi bi-arrow-left-right me-2"), "Apply Top Swap"],
                                id="apply-swap-btn",
                                size="sm",
                                className="calm-btn-sage fw-semibold rounded-2 px-3",
                                style=swap_btn_style,
                            ),
                        ],
                    ),
                ),

                dbc.Row(
                    className="g-4",
                    children=[
                        dbc.Col(
                            dbc.Card(
                                className="calm-card shadow-sm rounded-3 border-0 h-100",
                                children=dbc.CardBody(id="meal-gauges-container", className="p-4", children=gauges_panel),
                            ),
                            xs=12, lg=4,
                        ),
                        dbc.Col(
                            make_chart_card(
                                icon_cls="bi bi-pie-chart",
                                title="Calorie Source Breakdown",
                                subtitle="Share of calories from Carbs, Fat, and Protein",
                                body_component=dcc.Graph(id="meal-donut-chart", figure=donut_fig, config=GRAPH_CONFIG, style={"height": "345px"}),
                                accent=PASTEL["gold"],
                            ),
                            xs=12, lg=4,
                        ),
                        dbc.Col(
                            make_chart_card(
                                icon_cls="bi bi-bar-chart",
                                title="Daily Limit Drivers by Item",
                                subtitle="Stacked % contribution per item vs. active targets",
                                body_component=dcc.Graph(id="meal-contrib-chart", figure=contrib_fig, config=GRAPH_CONFIG, style={"height": "345px"}),
                                accent=PASTEL["coral"],
                            ),
                            xs=12, lg=4,
                        ),
                    ],
                ),
            ]
        )

    return brand_showcase, kpi_cols, filter_pills, tab_children


# Tab 2 Callback: Toggle All-Brands vs India-Only Sugar Breakdown
@app.callback(
    Output("sugar-breakdown-store", "data"),
    Output("sugar-breakdown-title", "children"),
    Output("sugar-breakdown-brand-chip", "children"),
    Output("sugar-breakdown-sub", "children"),
    Output("sugar-breakdown-chart", "figure"),
    Input("sugar-breakdown-toggle", "value"),
    State("brand-dropdown", "value"),
    State("calorie-slider", "value"),
    State("density-toggle", "value"),
    prevent_initial_call=True,
)
def toggle_sugar_breakdown(mode, selected_brands, cal_range, density_mode):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    fig, title_txt, sub_txt = build_sugar_breakdown_figure(cal_filtered, density_mode, breakdown_mode=mode)
    brand_chip = make_brand_badge("McDonald's India", compact=True) if mode == "india_added" else None
    return mode, title_txt, brand_chip, sub_txt, fig


# Tab 3 Callback: Snap 3D Cube Camera Presets
@app.callback(
    Output("cube-camera-store", "data"),
    Output("scatter-3d-chart", "figure"),
    Input("cube-camera-toggle", "value"),
    State("brand-dropdown", "value"),
    State("category-dropdown", "value"),
    State("calorie-slider", "value"),
    State("density-toggle", "value"),
    prevent_initial_call=True,
)
def switch_cube_camera(cam_key, selected_brands, selected_cat, cal_range, density_mode):
    brands = selected_brands if selected_brands else ALL_BRANDS
    cal_filtered = df[
        (df["Brand"].isin(brands))
        & (df["Calories"] >= cal_range[0])
        & (df["Calories"] <= cal_range[1])
    ]
    filtered = cal_filtered if selected_cat == "All Categories" else cal_filtered[cal_filtered["Category"] == selected_cat]
    return cam_key, build_3d_figure(filtered, selected_cat, density_mode, camera_key=cam_key)


# Tab 3 Callback: Live Head-to-Head Item Duel Updater
@app.callback(
    Output("duel-radar-chart", "figure"),
    Output("duel-delta-table", "children"),
    Output("duel-store", "data"),
    Input("duel-item-a", "value"),
    Input("duel-item-b", "value"),
    prevent_initial_call=True,
)
def update_duel(item_a, item_b):
    radar_fig, duel_table = build_duel_radar(item_a, item_b)
    return radar_fig, duel_table, {"a": item_a, "b": item_b}


# Tab 4 Callback: Custom Daily Target Quick Presets
@app.callback(
    Output("target-cal", "value"),
    Output("target-sugar", "value"),
    Output("target-sodium", "value"),
    Output("target-satfat", "value"),
    Output("target-protein", "value"),
    Input("target-preset-fda", "n_clicks"),
    Input("target-preset-lean", "n_clicks"),
    Input("target-preset-active", "n_clicks"),
    prevent_initial_call=True,
)
def apply_target_presets(n_fda, n_lean, n_active):
    trig = ctx.triggered_id
    if trig == "target-preset-lean":
        p = TARGET_PRESETS["lean"]
    elif trig == "target-preset-active":
        p = TARGET_PRESETS["active"]
    else:
        p = TARGET_PRESETS["fda"]
    return p["Calories"], p["Sugars"], p["Sodium"], p["Sat_Fat"], p["Protein"]


# Tab 4 Callback: One-Click "Apply Top Swap" Button
@app.callback(
    Output("meal-selector", "value"),
    Input("apply-swap-btn", "n_clicks"),
    State("meal-selector", "value"),
    State("top-swap-store", "data"),
    prevent_initial_call=True,
)
def apply_top_swap(n_clicks, current_items, top_swap):
    if not n_clicks or not top_swap or not current_items:
        return no_update
    rem_id = top_swap.get("remove")
    add_id = top_swap.get("add")
    updated = [add_id if item_id == rem_id else item_id for item_id in current_items]
    return list(dict.fromkeys(updated))


# Tab 4 Callback: Live Meal Builder & Custom Daily Targets Updater
@app.callback(
    Output("meal-gauges-container", "children"),
    Output("meal-swap-container", "children"),
    Output("apply-swap-btn", "style"),
    Output("top-swap-store", "data"),
    Output("meal-donut-chart", "figure"),
    Output("meal-contrib-chart", "figure"),
    Output("meal-items-store", "data"),
    Output("daily-targets-store", "data"),
    Input("meal-selector", "value"),
    Input("target-cal", "value"),
    Input("target-sugar", "value"),
    Input("target-sodium", "value"),
    Input("target-satfat", "value"),
    Input("target-protein", "value"),
)
def update_meal_builder(selected_ids, t_cal, t_sugar, t_sodium, t_satfat, t_protein):
    targets = _sanitize_targets({
        "Calories": t_cal,
        "Sugars": t_sugar,
        "Sodium": t_sodium,
        "Sat_Fat": t_satfat,
        "Protein": t_protein,
    })
    gauges, swap_ui, btn_style, top_swap, donut_fig, contrib_fig = build_meal_outputs(selected_ids, targets)
    return gauges, swap_ui, btn_style, top_swap, donut_fig, contrib_fig, selected_ids, targets


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)