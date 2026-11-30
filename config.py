"""Central settings - ITFE3 Final Project - Riga, Latvia (BSIT 3A, Group Blue).
Task: Neighbourhood-Relative Airbnb Price Segment Prediction.  Edit values HERE only."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"            # drop the Inside Airbnb files here (any file names, .csv or .csv.gz)
CLEAN = ROOT / "data" / "clean"        # stage 1 writes plain, verified CSV copies here
PROC = ROOT / "data" / "processed"     # Parquet tables
ART = ROOT / "artifacts"               # saved models + metrics + dashboard tables
for _d in (RAW, CLEAN, PROC, ART):
    _d.mkdir(parents=True, exist_ok=True)

CITY, COUNTRY = "Riga", "Latvia"
APP_NAME = "Riga Airbnb Price Benchmark"
LIVE_URL = "https://riga-airbnb-price-benchmark.streamlit.app"
GITHUB_URL = "https://github.com/Dumalos28/riga-airbnb-price-benchmark"
CLASS_GROUP = "BSIT 3A, Group Blue"
SNAPSHOT_LABEL = "25 September 2026"   # Inside Airbnb release date (the calendar itself starts on the scrape date)
SEED = 42
TEST_SIZE = 0.20

# ---- Assigned classification task (from the workbook's Student Project Briefs sheet) ----
PRICE_MIN, PRICE_MAX = 10, 1000        # valid nightly price range in the source file's displayed price units; outside = data error / outlier, removed
CAPACITY_BANDS = [0, 2, 4, 6, 1000]    # accommodates -> bands 1-2, 3-4, 5-6, 7+
CAPACITY_LABELS = ["1-2", "3-4", "5-6", "7+"]
MIN_PEER_SIZE = 5                      # a peer group needs >= 5 TRAINING listings, otherwise use the fallback chain
LABEL_ABOVE = "Above local peer median"
LABEL_BELOW = "At/below peer median"

# ---- Regression target (our definition): Annual Advertised Available Nights ----
# available_nights = number of the next 365 calendar days marked available='t' (aggregated from the 1.25M-row calendar).
# It measures ADVERTISED availability, not confirmed bookings or occupancy (host blocks look the same in the calendar).
ACTIVE_MIN_REVIEWS_12M = 1     # only used for analysis (dashboard), not for modelling
CURRENCY = "$"                 # price is shown in $ by the source file

# ---- Leakage: never model inputs ----
LEAKAGE_EXCLUDED = [
    "price, price per guest, price band, peer-group median price and any price-derived value (workbook rule)",
    "estimated_revenue_l365d, estimated_occupancy_l365d (ready-made Inside Airbnb columns)",
    "calendar-derived columns (blocked/available nights, availability rates): they ARE the regression target and are unknown for a new listing",
    "review counts, review scores, first/last review: unknown for a new listing and linked to demand",
    "availability_30/60/90/365 (calendar summaries stored in the listings file)",
]
MODEL_VERSION = "v1"
