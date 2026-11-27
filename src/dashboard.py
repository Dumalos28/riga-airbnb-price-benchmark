"""Small aggregate tables for the web-app dashboard (aggregate only - no host identities; RA 10173 / spec stage 6)."""
import numpy as np, pandas as pd
import config as C
from src.prep import peer_tables, label_above

def build(M: pd.DataFrame, pt: dict, log=print):
    D = M.copy(); D["y_above"], D["peer_ref"], D["peer_rule"] = label_above(D, pt)
    D["segment"] = np.where(D.y_above == 1, C.LABEL_ABOVE, C.LABEL_BELOW)
    nb = D.groupby("neighbourhood").agg(listings=("price", "size"), median_price=("price", "median"), share_above=("y_above", "mean"),
                                        avg_available_nights=("avail_nights", "mean")).round(3).reset_index().sort_values("listings", ascending=False)
    nb.to_csv(C.ART / "dash_neighbourhood.csv", index=False)
    rt = D.groupby("room_type").agg(listings=("price", "size"), median_price=("price", "median"), share_above=("y_above", "mean")).round(3).reset_index()
    rt.to_csv(C.ART / "dash_room_type.csv", index=False)
    D[["latitude", "longitude", "price", "segment", "room_type"]].dropna().to_csv(C.ART / "dash_map_points.csv", index=False)
    D[["neighbourhood", "room_type", "accommodates", "price", "segment", "avail_nights", "latitude", "longitude"]].dropna(subset=["latitude", "longitude"]).round(5).to_csv(C.ART / "dash_listings.csv", index=False)
    seg = D.groupby("segment").agg(listings=("price", "size"), median_price=("price", "median"),
                                   median_available_nights=("avail_nights", "median"), mean_available_nights=("avail_nights", "mean"),
                                   share_active=("is_active", "mean")).round(2).reset_index()
    seg.to_csv(C.ART / "dash_segment_availability.csv", index=False)
    cap = D.assign(band=D.accommodates.pipe(lambda s: pd.cut(s.fillna(2), C.CAPACITY_BANDS, labels=C.CAPACITY_LABELS))).groupby("band", observed=True) \
          .agg(listings=("price", "size"), median_price=("price", "median"), share_above=("y_above", "mean")).round(3).reset_index()
    cap.to_csv(C.ART / "dash_capacity.csv", index=False)
    log(f"  dashboard tables written ({len(nb)} neighbourhoods)")
    return {"neighbourhood": nb, "room_type": rt, "segment_availability": seg, "capacity": cap}
