"""STAGE 3 - DATA UNDERSTANDING & PREPARATION: build the model-ready training matrix, audit it, split, and build the
ASSIGNED classification label from TRAINING rows only.
LECTURE LINK: Weeks 6-8 (EDA, data audit, leakage), Week 9 (train/test split)."""
import json
import numpy as np, pandas as pd
import config as C
from src import tables, ingest, features as F

def build_matrix(etl, log=print):
    """listings (features) + calendar aggregates + review aggregates -> ONE ROW PER LISTING; both targets' ingredients"""
    L = pd.read_csv(ingest.clean_path("listings_detailed"), low_memory=False)
    audit = {"listings_rows": int(len(L)), "listing_ids_unique": bool(L["id"].is_unique)}
    X = F.from_listings(L); X.insert(0, "listing_id", L["id"].values)
    X["price"] = F.parse_price(L["price"]); X["latitude"] = pd.to_numeric(L["latitude"], errors="coerce").values
    X["longitude"] = pd.to_numeric(L["longitude"], errors="coerce").values
    X = X.merge(etl["cal_agg"], on="listing_id", how="left").merge(etl["reviews_agg"], on="listing_id", how="left")
    for c in ["reviews_total", "reviews_12m", "reviews_90d"]:
        X[c] = X[c].fillna(0).astype(int)
    audit.update(price_missing=int(X.price.isna().sum()), price_below_min=int((X.price < C.PRICE_MIN).sum()),
                 price_above_max=int((X.price > C.PRICE_MAX).sum()),
                 with_calendar=int(X.cal_days.notna().sum()), with_any_review=int((X.reviews_total > 0).sum()))
    valid = X.price.between(C.PRICE_MIN, C.PRICE_MAX)
    M = X[valid].copy().reset_index(drop=True)
    audit["valid_price_rows"] = int(len(M))
    # regression target (calendar-built): nights advertised as AVAILABLE in the next 365 calendar days
    M["avail_nights"] = (M.cal_days - M.blocked_nights).astype(float)
    M["is_active"] = (M.reviews_12m >= C.ACTIVE_MIN_REVIEWS_12M).astype(int)       # used for analysis only
    audit["active_listings"] = int(M.is_active.sum())
    audit["calendar_days_per_listing"] = [int(M.cal_days.min()), int(M.cal_days.max())]
    log(f"  matrix: {len(M):,} listings with valid price (of {len(L):,}); target avail_nights mean {M.avail_nights.mean():.1f}")
    return M, audit

def capacity_band(acc):
    return pd.cut(pd.to_numeric(acc, errors="coerce").fillna(2), C.CAPACITY_BANDS, labels=C.CAPACITY_LABELS).astype(str)

def peer_tables(train: pd.DataFrame):
    """Peer-group medians learned from TRAINING rows only, with a fallback chain for small groups."""
    t = train.assign(band=capacity_band(train.accommodates))
    def agg(keys):
        g = t.groupby(keys)["price"].agg(["median", "size"]).reset_index()
        return g.rename(columns={"median": "ref", "size": "n"})
    return {"g3": agg(["neighbourhood", "room_type", "band"]), "g2": agg(["neighbourhood", "room_type"]),
            "g1": agg(["room_type", "band"]), "g0": agg(["room_type"]), "global": float(t.price.median())}

def peer_reference(df: pd.DataFrame, pt: dict):
    """-> (reference median price, rule used) per row. Chain: neighbourhood+room+band -> neighbourhood+room -> room+band -> room -> global"""
    d = df[["neighbourhood", "room_type", "accommodates"]].copy(); d["band"] = capacity_band(d.accommodates)
    ref = pd.Series(np.nan, index=d.index); rule = pd.Series("", index=d.index)
    steps = [("g3", ["neighbourhood", "room_type", "band"], "neighbourhood+room+capacity"),
             ("g2", ["neighbourhood", "room_type"], "neighbourhood+room"),
             ("g1", ["room_type", "band"], "room+capacity"), ("g0", ["room_type"], "room")]
    for key, cols, name in steps:
        tab = pt[key]; tab = tab[tab.n >= C.MIN_PEER_SIZE]
        m = d[cols].merge(tab[cols + ["ref"]], on=cols, how="left")["ref"].values
        take = ref.isna().values & ~np.isnan(m)
        ref[take] = m[take]; rule[take] = name
    miss = ref.isna(); ref[miss] = pt["global"]; rule[miss] = "global"
    return ref.values, rule.values

def label_above(df, pt):
    ref, rule = peer_reference(df, pt)
    return (df.price.values > ref).astype(int), ref, rule

def split_and_label(M: pd.DataFrame, log=print):
    """Stratified 80/20 split. Stratification uses a PRELIMINARY label from all rows (only to balance the split); the
    FINAL label of every row uses peer medians from TRAINING rows only, so no test price leaks into the label rule."""
    from sklearn.model_selection import train_test_split
    prelim, _, _ = label_above(M, peer_tables(M))
    tr_idx, te_idx = train_test_split(np.arange(len(M)), test_size=C.TEST_SIZE, random_state=C.SEED, stratify=prelim)
    train, test = M.iloc[tr_idx].copy(), M.iloc[te_idx].copy()
    pt = peer_tables(train)
    for d in (train, test):
        d["y_above"], d["peer_ref"], d["peer_rule"] = label_above(d, pt)
    info = {"train_rows": int(len(train)), "test_rows": int(len(test)),
            "train_above_rate": round(float(train.y_above.mean()), 4), "test_above_rate": round(float(test.y_above.mean()), 4),
            "peer_rule_share_train": train.peer_rule.value_counts(normalize=True).round(3).to_dict(),
            "peer_rule_share_test": test.peer_rule.value_counts(normalize=True).round(3).to_dict(),
            "peer_groups_g3": int(len(pt["g3"])), "peer_groups_g3_ge_min": int((pt["g3"].n >= C.MIN_PEER_SIZE).sum())}
    log(f"  split: train {len(train):,} / test {len(test):,}; above-median rate train {info['train_above_rate']} test {info['test_above_rate']}")
    log(f"  peer groups (neighbourhood+room+capacity): {info['peer_groups_g3']} total, {info['peer_groups_g3_ge_min']} with >= {C.MIN_PEER_SIZE} training listings; rule share (train) {info['peer_rule_share_train']}")
    return train, test, pt, info

def save_matrix(M, audit):
    tables.write_table(M, "training_matrix")
    (C.ART / "data_audit.json").write_text(json.dumps(audit, indent=2, default=str))
