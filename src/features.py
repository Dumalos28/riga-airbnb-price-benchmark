"""Feature engineering from an Inside Airbnb DETAILED LISTINGS table - ONE implementation shared by the ETL
(stage 2/3) and the web app (so training and serving use exactly the same transformation).
LECTURE LINK: Weeks 6-8 (data preparation, encoding, feature engineering)."""
import re
import numpy as np, pandas as pd

CAT = ["room_type", "property_type", "neighbourhood"]
NUM = ["accommodates", "bedrooms", "beds", "bathrooms", "amenities_count",
       "am_wifi", "am_ac", "am_kitchen", "am_elevator", "am_parking", "am_washer", "am_workspace",
       "host_tenure_years", "host_listings_count"]
FEATURES = CAT + NUM            # the ONLY model inputs - none is price-derived
AMENITY_FLAGS = {"am_wifi": r"wifi", "am_ac": r"air conditioning|\bac\b", "am_kitchen": r"kitchen",
                 "am_elevator": r"elevator", "am_parking": r"parking", "am_washer": r"washer", "am_workspace": r"workspace"}

def fix_text(x):
    """Repair UTF-8 text that was mis-decoded as latin-1 ('VecpilsÄ\x93ta' -> 'Vecpilsēta'); unchanged if already clean."""
    if not isinstance(x, str): return x
    try:
        return x.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return x

def parse_price(s):
    """'$1,250.00' / '€35' / 35 -> float (NaN if not a number)"""
    return pd.to_numeric(pd.Series(s).astype(str).str.replace(r"[^0-9.]", "", regex=True).replace("", np.nan), errors="coerce").values

def _bathrooms(df):
    b = pd.to_numeric(df["bathrooms"], errors="coerce") if "bathrooms" in df else pd.Series(np.nan, index=df.index)
    if "bathrooms_text" in df:                                   # this snapshot stores bathrooms as text ("1.5 shared baths")
        t = df["bathrooms_text"].fillna("").astype(str).str.lower()
        num = pd.to_numeric(t.str.extract(r"(\d+\.?\d*)")[0], errors="coerce")
        num[num.isna() & t.str.contains("half", regex=False)] = 0.5
        b = b.fillna(num)
    return b

def from_listings(df: pd.DataFrame) -> pd.DataFrame:
    """Inside Airbnb detailed-listings rows -> model feature table (index preserved)."""
    out = pd.DataFrame(index=df.index)
    out["room_type"] = df["room_type"].fillna("Unknown")
    out["property_type"] = df["property_type"].fillna("Unknown") if "property_type" in df else "Unknown"
    nb = "neighbourhood_cleansed" if "neighbourhood_cleansed" in df else "neighbourhood"
    out["neighbourhood"] = df[nb].fillna("Unknown").map(fix_text)
    for c in ["accommodates", "bedrooms", "beds"]:
        out[c] = pd.to_numeric(df[c], errors="coerce") if c in df else np.nan
    out["bathrooms"] = _bathrooms(df)
    am = df["amenities"].fillna("[]").astype(str).str.lower() if "amenities" in df else pd.Series("[]", index=df.index)
    out["amenities_count"] = np.where(am.isin(["[]", ""]), 0, am.str.count('",') + 1)
    for k, pat in AMENITY_FLAGS.items():
        out[k] = am.str.contains(pat, regex=True).astype(int)
    if "hosts_time_as_host_years" in df:
        out["host_tenure_years"] = pd.to_numeric(df["hosts_time_as_host_years"], errors="coerce") + \
                                   pd.to_numeric(df.get("hosts_time_as_host_months", 0), errors="coerce").fillna(0) / 12.0
    elif "host_since" in df:
        out["host_tenure_years"] = (pd.Timestamp.today() - pd.to_datetime(df["host_since"], errors="coerce")).dt.days / 365.25
    else:
        out["host_tenure_years"] = np.nan
    hl = "calculated_host_listings_count" if "calculated_host_listings_count" in df else "host_listings_count"
    out["host_listings_count"] = pd.to_numeric(df[hl], errors="coerce") if hl in df else np.nan
    return out[FEATURES]

def is_inside_airbnb_listings(df):
    return {"room_type", "amenities"} <= set(df.columns) and ("bathrooms_text" in df.columns or "hosts_time_as_host_years" in df.columns)
