"""Tiny storage layer: Parquet when possible (DuckDB or pyarrow), CSV as a safe fallback.
LECTURE LINK: Weeks 4 & 8 (columnar storage / Parquet)."""
import config as C

def _has(mod):
    try:
        __import__(mod); return True
    except Exception:
        return False

HAS_DUCKDB, HAS_PYARROW = _has("duckdb"), _has("pyarrow")

def table_path(name):
    pq, csv = C.PROC / f"{name}.parquet", C.PROC / f"{name}.csv"
    return pq if pq.exists() else (csv if csv.exists() else None)

def write_table(df, name, log=print):
    """Write a DataFrame as Parquet (preferred) or CSV. Returns the path written."""
    pq = C.PROC / f"{name}.parquet"
    if HAS_DUCKDB:
        import duckdb
        con = duckdb.connect(); con.register("t", df)
        con.execute(f"COPY t TO '{pq.as_posix()}' (FORMAT PARQUET)"); con.close(); return pq
    if HAS_PYARROW:
        df.to_parquet(pq, index=False); return pq
    csv = C.PROC / f"{name}.csv"
    df.to_csv(csv, index=False); log(f"  [info] no duckdb/pyarrow: saved {name} as CSV instead of Parquet")
    return csv

def read_table(name):
    import pandas as pd
    p = table_path(name)
    if p is None:
        raise FileNotFoundError(f"table '{name}' not found in {C.PROC} - run the earlier stage first")
    if p.suffix == ".parquet":
        if HAS_DUCKDB:
            import duckdb
            return duckdb.connect().execute(f"SELECT * FROM '{p.as_posix()}'").df()
        return pd.read_parquet(p)
    return pd.read_csv(p)
