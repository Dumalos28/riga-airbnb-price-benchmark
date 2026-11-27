"""ONE inference path used by the web app (single prediction AND uploaded files): raw inputs -> the same feature
engineering as training -> saved models. The app never retrains.   LECTURE LINK: Week 14 (deployment)."""
import numpy as np, pandas as pd, joblib
import config as C
from src import features as F
from src.prep import peer_reference

def load_bundle(path=None):
    return joblib.load(path or (C.ART / "model_bundle.joblib"))

def to_features(df: pd.DataFrame, bundle: dict):
    """Accepts (a) a raw Inside Airbnb detailed-listings file or (b) simple columns named like the model inputs."""
    d = df.copy(); d.columns = [str(c).strip() for c in d.columns]
    if F.is_inside_airbnb_listings(d):
        X = F.from_listings(d)
        kind = "Inside Airbnb detailed listings"
    else:
        X = pd.DataFrame(index=d.index)
        for c in bundle["features"]:
            X[c] = d[c] if c in d.columns else bundle["defaults"][c]
        kind = "simple columns"
    for c in bundle["num"]:
        X[c] = pd.to_numeric(X[c], errors="coerce").fillna(bundle["defaults"][c])
    for c in bundle["cat"]:
        X[c] = X[c].astype(str).replace({"nan": bundle["defaults"][c], "None": bundle["defaults"][c], "": bundle["defaults"][c]})
    price = None
    for name in ("price", "nightly_price", "intended_price"):
        if name in d.columns:
            price = F.parse_price(d[name]); break
    return X[bundle["features"]], price, kind

def predict(df: pd.DataFrame, bundle: dict):
    X, price, kind = to_features(df, bundle)
    proba = bundle["clf"].predict_proba(X)[:, 1]
    above = proba >= bundle["threshold"]
    ref, rule = peer_reference(X.assign(price=0), bundle["peer_tables"])
    fair = np.exp(bundle["bu"].predict(X))
    nights = np.clip(bundle["reg"].predict(X), 0, 365)
    out = pd.DataFrame({
        "predicted_segment": np.where(above, bundle["labels"]["above"], bundle["labels"]["below"]),
        "probability_above": proba.round(3), "peer_median_price_usd": np.round(ref, 1), "peer_rule": rule,
        "fair_price_usd": np.round(fair, 0), "predicted_available_nights": np.round(nights, 0)}, index=df.index)
    if price is not None:
        p = pd.Series(price, index=df.index)
        out["listed_price_usd"] = p
        out["actual_segment"] = np.where(p.isna(), "", np.where(p > ref, bundle["labels"]["above"], bundle["labels"]["below"]))
        out["price_vs_fair_pct"] = ((p - fair) / fair * 100).round(1)
    return out, X, kind

def template_frame(bundle, n=2):
    cols = ["room_type", "property_type", "neighbourhood", "accommodates", "bedrooms", "beds", "bathrooms", "amenities_count",
            "am_wifi", "am_ac", "am_kitchen", "am_elevator", "am_parking", "am_washer", "am_workspace",
            "host_tenure_years", "host_listings_count"]
    row = {c: bundle["defaults"][c] for c in cols}
    t = pd.DataFrame([row] * n); t["price"] = ["", ""][:n]
    return t
