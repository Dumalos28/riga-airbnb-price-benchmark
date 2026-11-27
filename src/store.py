"""Local analytical DATABASE for the web app: DuckDB file (artifacts/riga_airbnb.duckdb) + Parquet tables.
The app reads aggregated data from the database, so it does not depend on the raw CSV files. If DuckDB is not installed the
same data is read from the small CSV tables, so the app still works.   LECTURE LINK: Weeks 4 & 8 (DuckDB, Parquet, scalable storage)."""
import numpy as np, pandas as pd
import config as C
from src import tables

DB = C.ART / "riga_airbnb.duckdb"
LIST_COLS = ["neighbourhood", "room_type", "accommodates", "price", "segment", "avail_nights", "latitude", "longitude"]

def db_ready():
    return tables.HAS_DUCKDB and DB.exists()

def build_database(M=None, log=print):
    """Create the DuckDB database from the processed tables (called by the pipeline; safe to skip)."""
    if not tables.HAS_DUCKDB:
        log("  [skip] duckdb not installed - database file not created (the app uses the CSV tables instead)"); return None
    import duckdb
    src = {"listings": C.ART / "dash_listings.csv", "neighbourhood_summary": C.ART / "dash_neighbourhood.csv",
           "reviews_monthly": C.ART / "dash_reviews_monthly.csv", "availability_monthly": C.ART / "dash_availability_monthly.csv",
           "room_types": C.ART / "dash_room_type.csv", "segment_availability": C.ART / "dash_segment_availability.csv"}
    con = duckdb.connect(str(DB)); out = {}
    for name, p in src.items():
        if p.exists():
            con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv_auto('{p.as_posix()}', header=true)")
            out[name] = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    for t in ("cal_agg", "reviews_agg", "training_matrix"):
        p = tables.table_path(t)
        if p is not None:
            con.execute(f"CREATE OR REPLACE TABLE {t} AS SELECT * FROM " + (f"'{p.as_posix()}'" if p.suffix == ".parquet" else f"read_csv_auto('{p.as_posix()}', header=true)"))
            out[t] = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    con.close(); log(f"  database written: {DB.name} tables {out}"); return out

def _listings_csv():
    p = C.ART / "dash_listings.csv"
    return pd.read_csv(p) if p.exists() else None

def explore(neighbourhood="All", room_type="All", cap_min=1, cap_max=16):
    """Filter the listings (database or CSV) and return the filtered rows + the source used."""
    nb, rt = neighbourhood or "All", room_type or "All"
    if db_ready():
        try:
            import duckdb
            con = duckdb.connect(str(DB), read_only=True)
            df = con.execute("SELECT " + ", ".join(LIST_COLS) + " FROM listings WHERE (? = 'All' OR neighbourhood = ?) AND (? = 'All' OR room_type = ?) "
                             "AND accommodates BETWEEN ? AND ?", [nb, nb, rt, rt, cap_min, cap_max]).df(); con.close()
            return df, "DuckDB database"
        except Exception:
            pass
    d = _listings_csv()
    if d is None:
        return pd.DataFrame(columns=LIST_COLS), "none"
    if nb != "All": d = d[d.neighbourhood == nb]
    if rt != "All": d = d[d.room_type == rt]
    return d[(d.accommodates >= cap_min) & (d.accommodates <= cap_max)][LIST_COLS], "CSV table"

def options():
    d = _listings_csv()
    if d is None: return ["All"], ["All"]
    return ["All"] + sorted(d.neighbourhood.dropna().unique().tolist()), ["All"] + sorted(d.room_type.dropna().unique().tolist())
