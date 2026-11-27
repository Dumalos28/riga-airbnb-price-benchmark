"""LARGE-FILE ENGINE: score a CSV of any size in fixed-size chunks. Memory stays flat (only one chunk + small running totals are in RAM),
results are streamed to disk (CSV, converted to Parquet when DuckDB is available) and the dashboard is built from running aggregates.
LECTURE LINK: Weeks 1-3 (chunked processing), Weeks 4 & 8 (Parquet/DuckDB)."""
import gzip, time, uuid
from collections import defaultdict
from pathlib import Path
import numpy as np, pandas as pd
import config as C
from src.core import predict

FAIR_EDGES = [0, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 1e9]

def _compression(path):
    with open(path, "rb") as f:
        return "gzip" if f.read(2) == b"\x1f\x8b" else None

def score_stream(path, bundle, chunk_rows=50_000, progress=None, out_dir=None, max_rows=None):
    path = Path(path); out_dir = Path(out_dir or (C.ROOT / "outputs")); out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / f"scored_{uuid.uuid4().hex[:8]}.csv"
    t0 = time.time(); total = 0; first = True; kind = ""
    seg = defaultdict(int); nb = defaultdict(lambda: [0, 0]); room = defaultdict(lambda: [0, 0.0]); hist = np.zeros(len(FAIR_EDGES) - 1, dtype=np.int64)
    sums = {"fair": 0.0, "avail": 0.0, "n_price": 0, "match": 0, "gap": 0.0}
    preview = None; size = path.stat().st_size
    for chunk in pd.read_csv(path, chunksize=chunk_rows, low_memory=False, compression=_compression(path) or "infer"):
        if max_rows and total >= max_rows: break
        res, X, kind = predict(chunk, bundle)
        above = (res.predicted_segment == C.LABEL_ABOVE).values
        for s, n in res.predicted_segment.value_counts().items(): seg[s] += int(n)
        g = pd.DataFrame({"nb": X.neighbourhood.values, "above": above}).groupby("nb")["above"].agg(["sum", "size"])
        for k, r in g.iterrows(): nb[k][0] += int(r["sum"]); nb[k][1] += int(r["size"])
        r2 = pd.DataFrame({"room": X.room_type.values, "av": res.predicted_available_nights.values}).groupby("room")["av"].agg(["sum", "size"])
        for k, r in r2.iterrows(): room[k][0] += int(r["size"]); room[k][1] += float(r["sum"])
        hist += np.histogram(res.fair_price_usd.values, bins=FAIR_EDGES)[0]
        sums["fair"] += float(res.fair_price_usd.sum()); sums["avail"] += float(res.predicted_available_nights.sum())
        if "actual_segment" in res:
            ok = res.actual_segment.values != ""
            sums["n_price"] += int(ok.sum()); sums["match"] += int((res.predicted_segment.values[ok] == res.actual_segment.values[ok]).sum())
        out = pd.concat([X[["neighbourhood", "room_type"]].reset_index(drop=True), res.reset_index(drop=True)], axis=1)
        out.to_csv(out_csv, mode="w" if first else "a", header=first, index=False)
        if preview is None: preview = out.head(200)
        first = False; total += len(chunk)
        if progress: progress(total)
    secs = max(time.time() - t0, 1e-9)
    parquet = None
    try:
        from src import tables
        if tables.HAS_DUCKDB and total:
            import duckdb
            parquet = out_csv.with_suffix(".parquet")
            duckdb.connect().execute(f"COPY (SELECT * FROM read_csv_auto('{out_csv.as_posix()}', header=true)) TO '{parquet.as_posix()}' (FORMAT PARQUET)")
    except Exception:
        parquet = None
    seg_df = pd.Series(seg, name="rows").rename_axis("segment").reset_index()
    nb_df = pd.DataFrame([(k, v[1], v[0] / v[1]) for k, v in nb.items()], columns=["neighbourhood", "rows", "share_above"]).sort_values("rows", ascending=False)
    room_df = pd.DataFrame([(k, v[0], v[1] / v[0]) for k, v in room.items()], columns=["room_type", "rows", "mean_predicted_available_nights"])
    labels = [f"${int(a)}-{int(b)}" if b < 1e8 else f"${int(a)}+" for a, b in zip(FAIR_EDGES[:-1], FAIR_EDGES[1:])]
    return {"rows": total, "kind": kind, "seg": seg_df, "nb": nb_df, "room": room_df, "fair_hist": pd.DataFrame({"fair_price_band": labels, "rows": hist}),
            "kpi": {"above_share": seg.get(C.LABEL_ABOVE, 0) / max(total, 1), "median_like_fair": sums["fair"] / max(total, 1),
                    "mean_avail": sums["avail"] / max(total, 1), "n_price": sums["n_price"], "agreement": sums["match"] / max(sums["n_price"], 1)},
            "preview": preview, "csv": out_csv, "parquet": parquet,
            "perf": {"seconds": round(secs, 2), "rows_per_second": int(total / secs), "input_mb": round(size / 1e6, 1), "chunk_rows": chunk_rows}}
