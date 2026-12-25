"""Fixed choices for the project. Anything here is a research decision; see docs/methodology.md."""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"              # caches, gitignored
PRICES = ROOT / "data" / "prices"        # raw share prices, gitignored, never redistributed
REFERENCE = ROOT / "data" / "reference"  # coded evidence and other frozen inputs, committed
PROCESSED = ROOT / "data" / "processed"  # outputs of the build, committed

USER_AGENT = "research-script/1.0"

# ---- Event -----------------------------------------------------------------
EVENT_NAME = "Strait of Hormuz closure, 2026"
DISRUPTION_START = date(2026, 2, 28)   # Saturday: hostilities begin, transits start to collapse
EVENT_TRADING_DAY = date(2026, 3, 2)   # first US trading session after the start
FILING_CUTOFF = date(2026, 2, 27)      # last day a 10-K may be filed and still count

# ---- Transit series ---------------------------------------------------------
PORTWATCH_URL = (
    "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/"
    "Daily_Chokepoints_Data/FeatureServer/0/query"
)
# PortWatch id -> (series name, corridor). Cape of Good Hope is context: it is where
# Red Sea traffic is diverted to, not a chokepoint we score.
SERIES = {
    "chokepoint6": ("Strait of Hormuz", "Hormuz"),
    "chokepoint1": ("Suez Canal", "Suez / Red Sea"),
    "chokepoint4": ("Bab el-Mandeb Strait", "Suez / Red Sea"),
    "chokepoint2": ("Panama Canal", "Panama"),
    "chokepoint7": ("Cape of Good Hope", "Diversion route"),
}

# ---- Company universe --------------------------------------------------------
REVENUE_YEAR = 2024
MIN_REVENUE = 250_000_000
MAX_FILING_AGE_DAYS = 400
COMPANIES_PER_GROUP = 3
# Group -> SEC industry (SIC) codes. The three largest listed 10-K filers by revenue are taken
# from each group, so no company is chosen by name or by how its stock did.
GROUPS = {
    "Integrated oil and refining": [2911],
    "Oil and gas producers": [1311],
    "Oilfield services": [1381, 1389, 3533],
    "Gas pipelines": [4922, 4923],
    "LNG export and gas distribution": [4924],
    "Freight shipping": [4400, 4412],
    "Chemicals and plastics": [2800, 2810, 2820, 2821, 2860],
    "Fertilizer and crop inputs": [2870],
    "Airlines": [4512],
    "Parcel, trucking and logistics": [4210, 4213, 4513, 4731],
    "Apparel and footwear": [2300, 3021],
    "Control: health insurers": [6324],
}
# Few freight shippers file 10-Ks (most are foreign and file 20-Fs), and they are the industry
# closest to the question, so this group keeps every eligible company instead of three.
KEEP_ALL = {"Freight shipping"}
# Partnership consolidated by Cheniere Energy, which is already in the universe.
SUBSIDIARY_CIKS = {1383650}
# SIC 4400 mixes cargo and cruise lines. These are cruise operators, so they are left out.
CRUISE_CIKS = {815097, 884887, 1318742, 1513761}
