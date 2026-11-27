"""STAGE 2 - SCALABLE ETL: aggregate the FULL calendar (listings x 365 days) and reviews to ONE ROW PER LISTING.
Engine: DuckDB over Parquet (server-side SQL aggregation).  If DuckDB is not installed the SAME aggregates are
computed with chunked pandas, so the pipeline still runs.  tools/verify_etl_pandas.py compares both engines.
LECTURE LINK: Weeks 4 & 8 (scalable ETL, DuckDB, Parquet), Weeks 6-8 (EDA)."""
import json, time
import numpy as np, pandas as pd
import config as C
from src import tables, ingest

CAL_COUNT_COLS = ["cal_days", "blocked_nights", "blocked_30d", "blocked_90d", "wk_days", "wk_blocked",
                  "su_days", "su_blocked", "wi_days", "wi_blocked"]

def _src(t):
    """source for DuckDB: staged Parquet if present, else the cleaned CSV"""
    p = C.PROC / f"{t}.parquet"
    return p if p.exists() else ingest.clean_path(t)

def _reviews_name():
    return "reviews_summary" if ingest.clean_path_exists("reviews_summary") else "reviews_detailed"

def _from(path):
    return f"'{path.as_posix()}'" if path.suffix == ".parquet" else f"read_csv_auto('{path.as_posix()}', header=true)"

def snapshot_date():
    """first date of the calendar = the scrape date of the snapshot"""
    if tables.HAS_DUCKDB:
        import duckdb
        return str(duckdb.connect().execute(f"SELECT MIN(CAST(date AS DATE)) FROM {_from(_src('calendar'))}").fetchone()[0])[:10]
    m = None
    for ch in pd.read_csv(ingest.clean_path("calendar"), usecols=["date"], chunksize=500_000):
        v = ch["date"].min(); m = v if m is None or v < m else m
    return str(m)[:10]

# ------------------------------------------------------------------------------------------ calendar
def calendar_duckdb(snap, log):
    import duckdb
    con = duckdb.connect(); src = _from(_src("calendar"))
    con.execute(f"""CREATE VIEW cal AS SELECT CAST(listing_id AS BIGINT) AS listing_id, CAST(date AS DATE) AS d,
        (CAST(available AS VARCHAR) IN ('t','true','TRUE')) AS is_avail, CAST(minimum_nights AS DOUBLE) AS min_n FROM {src}""")
    df = con.execute(f"""SELECT listing_id, COUNT(*) AS cal_days,
        SUM(CASE WHEN is_avail THEN 0 ELSE 1 END) AS blocked_nights,
        SUM(CASE WHEN NOT is_avail AND d < DATE '{snap}' + 30 THEN 1 ELSE 0 END) AS blocked_30d,
        SUM(CASE WHEN NOT is_avail AND d < DATE '{snap}' + 90 THEN 1 ELSE 0 END) AS blocked_90d,
        SUM(CASE WHEN isodow(d) IN (5, 6) THEN 1 ELSE 0 END) AS wk_days,
        SUM(CASE WHEN isodow(d) IN (5, 6) AND NOT is_avail THEN 1 ELSE 0 END) AS wk_blocked,
        SUM(CASE WHEN month(d) IN (6, 7, 8) THEN 1 ELSE 0 END) AS su_days,
        SUM(CASE WHEN month(d) IN (6, 7, 8) AND NOT is_avail THEN 1 ELSE 0 END) AS su_blocked,
        SUM(CASE WHEN month(d) IN (12, 1, 2) THEN 1 ELSE 0 END) AS wi_days,
        SUM(CASE WHEN month(d) IN (12, 1, 2) AND NOT is_avail THEN 1 ELSE 0 END) AS wi_blocked,
        MEDIAN(min_n) AS cal_min_nights_med, MAX(min_n) AS cal_min_nights_max
        FROM cal GROUP BY listing_id ORDER BY listing_id""").df()
    monthly = con.execute("""SELECT strftime(d, '%Y-%m') AS month, ROUND(AVG(CASE WHEN is_avail THEN 1.0 ELSE 0.0 END), 3) AS avail_rate,
        ROUND(AVG(min_n), 2) AS avg_min_nights FROM cal GROUP BY 1 ORDER BY 1""").df()
    n = con.execute("SELECT COUNT(*) FROM cal").fetchone()[0]; con.close()
    return df, monthly, n

def calendar_chunked(snap, log):
    snap_ts = pd.Timestamp(snap); parts, mins, mon, n = [], [], [], 0
    for ch in pd.read_csv(ingest.clean_path("calendar"), usecols=["listing_id", "date", "available", "minimum_nights"],
                          chunksize=250_000, parse_dates=["date"]):
        n += len(ch); b = ~ch["available"].astype(str).str.lower().isin(["t", "true"]); d = ch["date"]
        iso, mth = d.dt.dayofweek + 1, d.dt.month
        t = pd.DataFrame({"listing_id": ch["listing_id"], "cal_days": 1, "blocked_nights": b.astype(int),
                          "blocked_30d": (b & (d < snap_ts + pd.Timedelta(days=30))).astype(int),
                          "blocked_90d": (b & (d < snap_ts + pd.Timedelta(days=90))).astype(int),
                          "wk_days": iso.isin([5, 6]).astype(int), "wk_blocked": (iso.isin([5, 6]) & b).astype(int),
                          "su_days": mth.isin([6, 7, 8]).astype(int), "su_blocked": (mth.isin([6, 7, 8]) & b).astype(int),
                          "wi_days": mth.isin([12, 1, 2]).astype(int), "wi_blocked": (mth.isin([12, 1, 2]) & b).astype(int)})
        parts.append(t.groupby("listing_id").sum())
        mins.append(ch.groupby(["listing_id", "minimum_nights"]).size().rename("n").reset_index())
        mon.append(pd.DataFrame({"month": d.dt.strftime("%Y-%m"), "a": (~b).astype(int), "m": ch["minimum_nights"]})
                   .groupby("month").agg(s=("a", "sum"), c=("a", "size"), ms=("m", "sum")))
    df = pd.concat(parts).groupby(level=0).sum()
    mm = pd.concat(mins).groupby(["listing_id", "minimum_nights"], as_index=False)["n"].sum()
    mm = mm.sort_values(["listing_id", "minimum_nights"])
    mm["cs"] = mm.groupby("listing_id")["n"].cumsum(); tot = mm.groupby("listing_id")["n"].transform("sum")
    lo = mm[mm["cs"] >= (tot + 1) // 2].groupby("listing_id")["minimum_nights"].first()      # exact median from value counts
    hi = mm[mm["cs"] >= tot // 2 + 1].groupby("listing_id")["minimum_nights"].first()
    stat = pd.DataFrame({"cal_min_nights_med": (lo + hi) / 2, "cal_min_nights_max": mm.groupby("listing_id")["minimum_nights"].max()})
    df = df.join(stat).reset_index().sort_values("listing_id")
    mo = pd.concat(mon).groupby(level=0).sum()
    monthly = pd.DataFrame({"month": mo.index, "avail_rate": (mo.s / mo.c).round(3).values, "avg_min_nights": (mo.ms / mo.c).round(2).values})
    return df, monthly, n

def finish_calendar(df):
    out = df.copy()
    for c in CAL_COUNT_COLS:
        out[c] = out[c].astype("int64")                    # DuckDB returns HUGEINT sums as float/object
    out["avail_rate"] = 1 - out["blocked_nights"] / out["cal_days"]
    for a, b, c in [("weekend_blocked_share", "wk_blocked", "wk_days"), ("summer_blocked_share", "su_blocked", "su_days"),
                    ("winter_blocked_share", "wi_blocked", "wi_days")]:
        out[a] = (out[b] / out[c].where(out[c] > 0)).round(4)
    return out.drop(columns=["wk_days", "wk_blocked", "su_days", "su_blocked", "wi_days", "wi_blocked"])

# ------------------------------------------------------------------------------------------ reviews
def reviews_duckdb(snap):
    import duckdb
    con = duckdb.connect(); src = _from(_src(_reviews_name()))
    agg = con.execute(f"""SELECT CAST(listing_id AS BIGINT) AS listing_id, COUNT(*) AS reviews_total,
        SUM(CASE WHEN CAST(date AS DATE) > DATE '{snap}' - 365 THEN 1 ELSE 0 END) AS reviews_12m,
        SUM(CASE WHEN CAST(date AS DATE) > DATE '{snap}' - 90 THEN 1 ELSE 0 END) AS reviews_90d,
        MIN(CAST(date AS DATE)) AS first_review, MAX(CAST(date AS DATE)) AS last_review
        FROM {src} GROUP BY 1 ORDER BY 1""").df()
    monthly = con.execute(f"""SELECT strftime(CAST(date AS DATE), '%Y-%m') AS month, COUNT(*) AS reviews FROM {src}
        WHERE CAST(date AS DATE) >= DATE '2016-01-01' GROUP BY 1 ORDER BY 1""").df()
    n = con.execute(f"SELECT COUNT(*) FROM {src}").fetchone()[0]; con.close()
    return agg, monthly, n

def reviews_chunked(snap):
    s = pd.Timestamp(snap); parts, mon, n = [], [], 0
    for ch in pd.read_csv(ingest.clean_path(_reviews_name()), usecols=["listing_id", "date"], chunksize=250_000, parse_dates=["date"]):
        n += len(ch); d = ch["date"]
        t = pd.DataFrame({"listing_id": ch["listing_id"], "reviews_total": 1, "reviews_12m": (d > s - pd.Timedelta(days=365)).astype(int),
                          "reviews_90d": (d > s - pd.Timedelta(days=90)).astype(int), "first_review": d, "last_review": d})
        parts.append(t.groupby("listing_id").agg(reviews_total=("reviews_total", "sum"), reviews_12m=("reviews_12m", "sum"),
                     reviews_90d=("reviews_90d", "sum"), first_review=("first_review", "min"), last_review=("last_review", "max")))
        mon.append(d[d >= "2016-01-01"].dt.strftime("%Y-%m").value_counts())
    a = pd.concat(parts)
    agg = a.groupby(level=0).agg({"reviews_total": "sum", "reviews_12m": "sum", "reviews_90d": "sum",
                                  "first_review": "min", "last_review": "max"}).reset_index().sort_values("listing_id")
    monthly = pd.concat(mon).groupby(level=0).sum().rename("reviews").reset_index().rename(columns={"index": "month"})
    monthly.columns = ["month", "reviews"]
    return agg, monthly.sort_values("month"), n

# ------------------------------------------------------------------------------------------ driver
def run(log=print):
    t0 = time.time(); snap = snapshot_date(); engine = "duckdb" if tables.HAS_DUCKDB else "pandas-chunked"
    log(f"  engine: {engine}   snapshot (calendar start): {snap}")
    t = time.time()
    cal_raw, cal_month, n_cal = (calendar_duckdb if tables.HAS_DUCKDB else calendar_chunked)(snap, log)
    cal = finish_calendar(cal_raw); t_cal = time.time() - t
    log(f"  calendar : {n_cal:,} rows -> {len(cal):,} listings in {t_cal:.1f}s")
    t = time.time()
    rev, rev_month, n_rev = (reviews_duckdb(snap) if tables.HAS_DUCKDB else reviews_chunked(snap))
    log(f"  reviews  : {n_rev:,} rows -> {len(rev):,} listings in {time.time() - t:.1f}s")
    for c in ["reviews_total", "reviews_12m", "reviews_90d"]:
        rev[c] = rev[c].astype("int64")
    for c in ["first_review", "last_review"]:
        rev[c] = pd.to_datetime(rev[c])
    tables.write_table(cal, "cal_agg", log); tables.write_table(rev, "reviews_agg", log)
    cal_month.to_csv(C.ART / "dash_availability_monthly.csv", index=False)
    rev_month.to_csv(C.ART / "dash_reviews_monthly.csv", index=False)
    perf = {"engine": engine, "snapshot": snap, "calendar_rows": int(n_cal), "calendar_listings": int(len(cal)),
            "calendar_agg_seconds": round(t_cal, 2), "reviews_rows": int(n_rev), "total_seconds": round(time.time() - t0, 2)}
    (C.ART / "etl_perf.json").write_text(json.dumps(perf, indent=2))
    return {"snapshot": snap, "cal_agg": cal, "reviews_agg": rev, "perf": perf}
