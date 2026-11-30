"""Chunked bulk scoring engine for CSV and CSV.GZ inputs.

Only the current input chunk and small running aggregates are held in memory. The scored
CSV is appended to disk. Optional Parquet conversion and download-part generation are
separate post-processing steps and also work in bounded chunks.
"""
from __future__ import annotations

import gzip
import io
import time
import uuid
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

import config as C
from src.core import predict

FAIR_EDGES = [0, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 1e9]
DEFAULT_CHUNK_ROWS = 50_000


def _has_gzip_header(path: Path) -> bool:
    with path.open("rb") as handle:
        return handle.read(2) == b"\x1f\x8b"


def _csv_chunks(path: Path, chunk_rows: int):
    """Yield CSV chunks while retaining the raw file handle for approximate byte progress."""
    raw = path.open("rb")
    gzip_stream = None
    text_stream = None
    try:
        if _has_gzip_header(path):
            gzip_stream = gzip.GzipFile(fileobj=raw, mode="rb")
            text_stream = io.TextIOWrapper(gzip_stream, encoding="utf-8-sig", newline="")
        else:
            text_stream = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        reader = pd.read_csv(text_stream, chunksize=chunk_rows, low_memory=False)
        for chunk in reader:
            yield chunk, raw.tell()
    finally:
        if text_stream is not None:
            try:
                text_stream.close()
            except Exception:
                pass
        if gzip_stream is not None:
            try:
                gzip_stream.close()
            except Exception:
                pass
        try:
            raw.close()
        except Exception:
            pass


def score_stream(
    path,
    bundle,
    chunk_rows: int = DEFAULT_CHUNK_ROWS,
    progress=None,
    out_dir=None,
    max_rows=None,
):
    """Score a CSV/CSV.GZ input and return dashboard aggregates and disk paths.

    `progress`, when supplied, receives a dictionary with rows, fraction, bytes read,
    total bytes, elapsed seconds and processing rate. The percentage is deliberately
    approximate (the CSV parser can read ahead); the final callback always reaches 1.0.
    """
    path = Path(path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")
    if chunk_rows < 1:
        raise ValueError("chunk_rows must be greater than zero")
    if not (path.name.lower().endswith(".csv") or path.name.lower().endswith(".csv.gz")):
        raise ValueError("Chunked bulk scoring accepts .csv and .csv.gz files only")
    if path.stat().st_size == 0:
        raise ValueError("The selected CSV file is empty")

    output_dir = Path(out_dir or (C.ROOT / "outputs"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_csv = output_dir / f"riga_scored_{uuid.uuid4().hex[:10]}.csv"

    started = time.time()
    total_rows = 0
    first_chunk = True
    kind = ""
    last_fraction = 0.0
    segment_counts = defaultdict(int)
    neighbourhood_counts = defaultdict(lambda: [0, 0])
    room_totals = defaultdict(lambda: [0, 0.0])
    fair_histogram = np.zeros(len(FAIR_EDGES) - 1, dtype=np.int64)
    sums = {"fair": 0.0, "availability": 0.0, "priced_rows": 0, "matches": 0}
    preview = None
    file_size = path.stat().st_size

    try:
        for chunk, bytes_read in _csv_chunks(path, chunk_rows):
            if max_rows is not None and total_rows >= max_rows:
                break
            if max_rows is not None and total_rows + len(chunk) > max_rows:
                chunk = chunk.iloc[: max_rows - total_rows].copy()
            if chunk.empty:
                break

            predictions, features, kind = predict(chunk, bundle)
            above_mask = predictions["predicted_segment"].eq(C.LABEL_ABOVE).to_numpy()

            for label, count in predictions["predicted_segment"].value_counts(dropna=False).items():
                segment_counts[str(label)] += int(count)

            neighbourhood_groups = pd.DataFrame({
                "neighbourhood": features["neighbourhood"].astype(str).to_numpy(),
                "above": above_mask,
            }).groupby("neighbourhood", dropna=False)["above"].agg(["sum", "size"])
            for name, row in neighbourhood_groups.iterrows():
                neighbourhood_counts[str(name)][0] += int(row["sum"])
                neighbourhood_counts[str(name)][1] += int(row["size"])

            room_groups = pd.DataFrame({
                "room_type": features["room_type"].astype(str).to_numpy(),
                "available": predictions["predicted_available_nights"].to_numpy(),
            }).groupby("room_type", dropna=False)["available"].agg(["sum", "size"])
            for name, row in room_groups.iterrows():
                room_totals[str(name)][0] += int(row["size"])
                room_totals[str(name)][1] += float(row["sum"])

            fair_values = predictions["fair_price_usd"].to_numpy(dtype=float)
            fair_histogram += np.histogram(fair_values, bins=FAIR_EDGES)[0]
            sums["fair"] += float(np.nansum(fair_values))
            sums["availability"] += float(predictions["predicted_available_nights"].sum())

            if "actual_segment" in predictions.columns:
                actual = predictions["actual_segment"].fillna("").astype(str).to_numpy()
                valid = actual != ""
                sums["priced_rows"] += int(valid.sum())
                sums["matches"] += int((predictions["predicted_segment"].astype(str).to_numpy()[valid] == actual[valid]).sum())

            # Keep all source columns in the export. If a source already uses a generated
            # output name, prefix the source field so prediction columns remain unambiguous.
            source = chunk.copy().reset_index(drop=True)
            collisions = set(source.columns).intersection(predictions.columns)
            if collisions:
                source = source.rename(columns={name: f"input_{name}" for name in collisions})
            scored = pd.concat([source, predictions.reset_index(drop=True)], axis=1)
            scored.to_csv(output_csv, mode="w" if first_chunk else "a", header=first_chunk, index=False)
            if preview is None:
                preview = scored.head(200).copy()

            first_chunk = False
            total_rows += len(chunk)
            elapsed = max(time.time() - started, 1e-9)
            byte_fraction = (bytes_read / file_size) if file_size else 0.0
            # Keep the bar below 95% until all predictions have completed. The byte offset
            # may be ahead of the current row because the CSV parser buffers input.
            last_fraction = max(last_fraction, min(0.95, 0.90 * byte_fraction))
            if progress is not None:
                progress({
                    "rows": total_rows,
                    "fraction": last_fraction,
                    "bytes_read": min(int(bytes_read), file_size),
                    "total_bytes": file_size,
                    "elapsed": elapsed,
                    "rows_per_second": int(total_rows / elapsed),
                    "message": "reading and scoring chunks",
                })

    except pd.errors.EmptyDataError as exc:
        raise ValueError("The CSV has no header or readable columns") from exc
    except pd.errors.ParserError as exc:
        raise ValueError(f"The CSV structure could not be parsed: {exc}") from exc

    if total_rows == 0:
        raise ValueError("No data rows were found in the CSV")

    elapsed = max(time.time() - started, 1e-9)
    parquet_path = None
    try:
        from src import tables
        if tables.HAS_DUCKDB:
            import duckdb
            parquet_path = output_csv.with_suffix(".parquet")
            source_sql = output_csv.as_posix().replace("'", "''")
            target_sql = parquet_path.as_posix().replace("'", "''")
            connection = duckdb.connect()
            try:
                connection.execute(
                    f"COPY (SELECT * FROM read_csv_auto('{source_sql}', header=true)) "
                    f"TO '{target_sql}' (FORMAT PARQUET)"
                )
            finally:
                connection.close()
    except Exception:
        parquet_path = None

    segment_df = pd.Series(dict(segment_counts), name="rows").rename_axis("segment").reset_index()
    neighbourhood_df = pd.DataFrame(
        [(name, values[1], values[0] / max(values[1], 1)) for name, values in neighbourhood_counts.items()],
        columns=["neighbourhood", "rows", "share_above"],
    ).sort_values("rows", ascending=False)
    room_df = pd.DataFrame(
        [(name, values[0], values[1] / max(values[0], 1)) for name, values in room_totals.items()],
        columns=["room_type", "rows", "mean_predicted_available_nights"],
    )
    bands = [f"${int(low)}–{int(high)}" if high < 1e8 else f"${int(low)}+" for low, high in zip(FAIR_EDGES[:-1], FAIR_EDGES[1:])]
    result = {
        "rows": total_rows,
        "kind": kind,
        "seg": segment_df,
        "nb": neighbourhood_df,
        "room": room_df,
        "fair_hist": pd.DataFrame({"fair_price_band": bands, "rows": fair_histogram}),
        "kpi": {
            "above_share": segment_counts.get(C.LABEL_ABOVE, 0) / max(total_rows, 1),
            "mean_fair_price": sums["fair"] / max(total_rows, 1),
            "mean_available_nights": sums["availability"] / max(total_rows, 1),
            "priced_rows": sums["priced_rows"],
            "agreement": sums["matches"] / max(sums["priced_rows"], 1),
        },
        "preview": preview,
        "csv": output_csv,
        "parquet": parquet_path,
        "perf": {
            "seconds": round(elapsed, 2),
            "rows_per_second": int(total_rows / elapsed),
            "input_mb": round(file_size / 1_000_000, 1),
            "chunk_rows": chunk_rows,
        },
    }
    if progress is not None:
        progress({
            "rows": total_rows,
            "fraction": 1.0,
            "bytes_read": file_size,
            "total_bytes": file_size,
            "elapsed": elapsed,
            "rows_per_second": int(total_rows / elapsed),
            "message": "complete",
        })
    return result


def split_for_download(csv_path, max_part_mb: int = 80, read_chunk_rows: int = 10_000):
    """Split a large scored CSV into smaller self-contained CSV downloads.

    This post-process uses pandas chunks and writes each part to disk. Every part has its
    own header so it can be opened separately. Files below the threshold are returned as-is.
    """
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(path)
    part_limit = max_part_mb * 1024 * 1024
    if path.stat().st_size <= part_limit:
        return [path]

    output_paths = []
    part_number = 0
    current_path = None
    reader = pd.read_csv(path, chunksize=read_chunk_rows, low_memory=False)
    for frame in reader:
        if current_path is None or current_path.stat().st_size >= part_limit:
            part_number += 1
            current_path = path.with_name(f"{path.stem}_part_{part_number:03d}.csv")
            output_paths.append(current_path)
            frame.to_csv(current_path, index=False, mode="w", header=True)
        else:
            frame.to_csv(current_path, index=False, mode="a", header=False)
    return output_paths
