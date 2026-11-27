"""STAGE 1 - INGEST AT SCALE.
 1a  find the Inside Airbnb files whatever they are called (also .csv.gz, or a .csv that is really gzip) and
     write verified plain CSV copies to data/clean
 1b  stage the big files (calendar = listings x 365 days, reviews) to Parquet with MEASURED time/memory evidence
 1c  OPTIONAL: load into MongoDB in chunks, create indexes, run an aggregation
LECTURE LINK: Weeks 1-3 (chunked processing, memory/runtime profiling, MongoDB), Weeks 4 & 8 (Parquet/DuckDB)."""
import gzip, json, shutil, time, zipfile
import pandas as pd
import config as C
from src import tables

try:
    import psutil, os
    _proc = psutil.Process(os.getpid())
    def rss_mb(): return round(_proc.memory_info().rss / 1e6, 1)
except Exception:  # psutil missing -> time only
    def rss_mb(): return None

TYPES = ["listings_detailed", "listings_summary", "calendar", "reviews_detailed", "reviews_summary", "neighbourhoods", "geojson"]

def _is_gzip(p):
    with open(p, "rb") as f:
        return f.read(2) == b"\x1f\x8b"

def _open_text(p):
    return gzip.open(p, "rt", encoding="utf-8", newline="") if _is_gzip(p) else open(p, "r", encoding="utf-8", newline="")

def _header(p):
    with _open_text(p) as f:
        return [c.strip().strip('"') for c in f.readline().strip().split(",")]

def _content_size(p):
    """size of the file's CONTENT (gzip files: the uncompressed size stored in the gzip trailer)"""
    if _is_gzip(p):
        with open(p, "rb") as f:
            f.seek(-4, 2); return int.from_bytes(f.read(4), "little")
    return p.stat().st_size

def classify(p):
    """Identify an Inside Airbnb file from its CONTENT (header), not its name."""
    if p.suffix.lower() == ".geojson" or p.name.lower().endswith(".geojson"):
        return "geojson"
    try:
        cols = set(_header(p))
    except Exception:
        return None
    if {"listing_id", "date", "available"} <= cols: return "calendar"
    if {"listing_id", "date", "comments"} <= cols: return "reviews_detailed"
    if cols == {"listing_id", "date"}: return "reviews_summary"
    if {"listing_url", "amenities"} <= cols: return "listings_detailed"
    if {"id", "number_of_reviews", "price"} <= cols and "listing_url" not in cols: return "listings_summary"
    if {"neighbourhood_group", "neighbourhood"} == cols: return "neighbourhoods"
    return None

def prepare_clean(log=print):
    """1a - locate the files, unzip if needed, decompress renamed .gz files, write data/clean/<type>.csv"""
    for z in sorted(C.RAW.glob("*.zip")):
        out = C.RAW / ("_unzipped_" + z.stem)
        if not out.exists():
            log(f"  unzipping {z.name}"); zipfile.ZipFile(z).extractall(out)
    files = [p for p in C.RAW.rglob("*") if p.is_file() and p.name != ".gitkeep"]
    found = {}
    for p in files:
        t = classify(p)
        if t:
            found.setdefault(t, []).append(p)
    problems = []
    for t in TYPES:
        if t not in found: problems.append(f"missing: {t}")
        elif len(found[t]) > 1 and len({_content_size(x) for x in found[t]}) > 1:
            problems.append(f"more than one {t}: {[str(x.relative_to(C.RAW)) for x in found[t]]} - keep ONLY the September 2026 files in data/raw")
    optional = {"reviews_summary", "listings_summary", "geojson"}
    hard = [p for p in problems if not (p.startswith("missing") and p.split(": ")[1] in optional)]
    if hard:
        raise SystemExit("[Stage 1] cannot prepare the data:\n  " + "\n  ".join(hard) + f"\n  Put the Inside Airbnb files in {C.RAW}")
    report = {}
    for t, lst in found.items():
        src = lst[0]
        dst = C.CLEAN / (f"{t}.geojson" if t == "geojson" else f"{t}.csv")
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            if _is_gzip(src):
                with gzip.open(src, "rb") as a, open(dst, "wb") as b: shutil.copyfileobj(a, b)
                how = "decompressed (file was gzip)"
            else:
                shutil.copyfile(src, dst); how = "copied"
        else:
            how = "up to date"
        report[t] = {"source": str(src.relative_to(C.ROOT)), "clean": str(dst.relative_to(C.ROOT)), "action": how,
                     "size_mb": round(dst.stat().st_size / 1e6, 1)}
        log(f"  {t:<18} <- {src.name:<28} {how:<28} {report[t]['size_mb']} MB")
    return report

def clean_path(t):
    p = C.CLEAN / (f"{t}.geojson" if t == "geojson" else f"{t}.csv")
    if not p.exists():
        raise FileNotFoundError(f"{p} not found - run stage 1 (prepare_clean) first")
    return p

def stage_to_parquet(log=print):
    """1b - stage calendar and reviews to Parquet; record time / throughput / memory."""
    perf = {"engine": "duckdb" if tables.HAS_DUCKDB else "pandas-chunked"}
    for t in ["calendar", "reviews_summary" if clean_path_exists("reviews_summary") else "reviews_detailed"]:
        src = clean_path(t); t0 = time.time(); peak0 = rss_mb(); rows = 0
        if tables.HAS_DUCKDB:
            import duckdb
            con = duckdb.connect()
            dst = C.PROC / f"{t}.parquet"
            con.execute(f"COPY (SELECT * FROM read_csv_auto('{src.as_posix()}', header=true)) TO '{dst.as_posix()}' (FORMAT PARQUET)")
            rows = con.execute(f"SELECT COUNT(*) FROM '{dst.as_posix()}'").fetchone()[0]; con.close()
        else:  # chunked fallback: one pass in 250k-row chunks, never holds the whole file in memory
            for ch in pd.read_csv(src, chunksize=250_000):
                rows += len(ch)
            dst = src      # the cleaned CSV is read in chunks again by the ETL stage
        sec = time.time() - t0
        perf[t] = {"rows": int(rows), "seconds": round(sec, 2), "csv_mb": round(src.stat().st_size / 1e6, 1),
                   "staged_mb": round(dst.stat().st_size / 1e6, 1), "rows_per_second": int(rows / max(sec, 1e-9)),
                   "rss_mb_after": rss_mb()}
        log(f"  {t}: {rows:,} rows in {sec:.1f}s ({perf[t]['rows_per_second']:,} rows/s), {perf[t]['csv_mb']} MB csv -> {perf[t]['staged_mb']} MB staged")
    # evidence of why chunking/columnar matters: memory of a NAIVE full pandas load of the calendar
    naive = pd.read_csv(clean_path("calendar"))
    perf["calendar_naive_pandas_mb"] = round(naive.memory_usage(deep=True).sum() / 1e6, 1)
    perf["calendar_rows_x_cols"] = list(naive.shape); del naive
    (C.ART / "ingest_perf.json").write_text(json.dumps(perf, indent=2))
    log(f"  naive pandas load of the calendar would hold {perf['calendar_naive_pandas_mb']} MB in RAM")
    return perf

def clean_path_exists(t):
    return (C.CLEAN / f"{t}.csv").exists()

# ----------------------------------------------------------------------------- optional MongoDB
def mongo_db(timeout_ms=3000):
    from pymongo import MongoClient
    client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=timeout_ms)
    client.admin.command("ping")
    return client["airbnb_riga"]

def ingest_mongo(chunk=100_000, drop=False, log=print):
    """1c - OPTIONAL: chunked load into MongoDB + indexes + one aggregation (needs a running mongod)."""
    try:
        db = mongo_db()
    except Exception as e:
        log(f"  [skip] MongoDB not available ({type(e).__name__}); the pipeline continues with DuckDB/Parquet (allowed by the spec)")
        return None
    from datetime import datetime
    def load(name, path, tf=None):
        coll = db[name]
        if drop: coll.drop()
        if coll.estimated_document_count() == 0:
            n, t0 = 0, time.time()
            for ch in pd.read_csv(path, chunksize=chunk, low_memory=False):
                if tf: ch = tf(ch)
                coll.insert_many(ch.astype(object).where(ch.notna(), None).to_dict("records"), ordered=False); n += len(ch)
            log(f"  mongo.{name}: {n:,} docs in {time.time() - t0:.0f}s")
        return coll
    load("listings", clean_path("listings_detailed")).create_index("id", unique=True)
    db.listings.create_index("neighbourhood_cleansed")
    cal = load("calendar", clean_path("calendar"), lambda d: d.assign(date=pd.to_datetime(d["date"]),
              available=d["available"].astype(str).str.lower().isin(["t", "true"])))
    cal.create_index([("listing_id", 1), ("date", 1)])
    rev = load("reviews", clean_path("reviews_detailed"), lambda d: d.assign(date=pd.to_datetime(d["date"])))
    rev.create_index("listing_id")
    out = {"blocked_nights_total": next(iter(cal.aggregate([{"$match": {"available": False}}, {"$count": "n"}])), {"n": 0})["n"],
           "listings_docs": db.listings.count_documents({}), "reviews_docs": rev.estimated_document_count()}
    (C.ART / "mongo_check.json").write_text(json.dumps(out, indent=2)); log(f"  mongo aggregation check: {out}")
    return out
