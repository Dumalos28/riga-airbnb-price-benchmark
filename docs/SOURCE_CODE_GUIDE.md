# Source-Code Guide

## Application entry point

### `app.py`

This is the Streamlit application entry point. It loads `artifacts/model_bundle.joblib` through `src/core.py`, creates the sidebar navigation, applies the selected theme and routes the six app pages. It contains the page-level UI and the progress callback for bulk scoring.

### `config.py`

Contains the project root, raw/clean/processed/artifact paths, city and snapshot labels, classification labels, price eligibility bounds, peer capacity bands, leakage exclusions and public project URLs. Change project-wide settings here rather than scattering constants across the code.

### `src/ui.py`

Contains the three theme palettes and CSS design system. Theme selection changes colors only. The helper functions produce consistent top bars, section labels, KPI cards, explanatory cards and prediction banners.

## Shared prediction path

### `src/core.py`

- `load_bundle()` loads the serialized model bundle.
- `to_features()` accepts raw Inside Airbnb detailed listings or simplified template-style columns and builds the exact feature set expected by training.
- `predict()` runs classification and both regressors and returns row-level predictions.
- `template_frame()` creates a CSV starter template.

Single-listing Price Check and Bulk Analysis both call this prediction path. Keeping one path reduces the risk that uploaded files use different feature handling from the form.

## Large-file processing

### `src/bigdata.py`

`score_stream()` reads `.csv` and `.csv.gz` using `pandas.read_csv(..., chunksize=...)`. For each chunk it:

1. Runs `src.core.predict()`.
2. Accumulates counts by price segment and neighbourhood.
3. Accumulates average predicted available nights by room type.
4. Updates a fair-price histogram and running summary totals.
5. Appends source columns plus prediction columns to a result CSV on disk.
6. Sends row, byte and elapsed-time information to the Streamlit progress callback.

Only the active chunk and compact aggregation counters are held in working memory. The output file and optional Parquet copy consume disk space. `split_for_download()` creates smaller header-complete CSV parts for browser downloads when the main output is above the part-size threshold.

The progress percentage is approximate because the CSV parser may buffer/read ahead. Row counts and the current processing rate remain visible. Excel is handled separately by the UI as a convenience path and is capped at 200,000 rows; use CSV/CSV.GZ for large data.

## Analytical data access

### `src/store.py`

Queries `artifacts/riga_airbnb.duckdb` if available, especially the listing-level table used by Explore Riga. If DuckDB is absent or the query fails, it reads the compact CSV tables from `artifacts/`.

### `src/dashboard.py`

Builds compact dashboard summary tables from the prepared listing matrix and peer references during the modelling pipeline.

### `src/tables.py`

Centralizes the optional DuckDB/Parquet availability and path handling used by the pipeline.

## Pipeline modules

| File | Responsibility |
|---|---|
| `src/ingest.py` | Find source files by content, decompress when needed, audit and stage source data. |
| `src/etl.py` | Aggregate the full calendar and reviews using DuckDB or chunked pandas. |
| `src/features.py` | Detect raw listing format, parse and construct model features from listing attributes. |
| `src/prep.py` | Clean data, build targets, handle missing values, construct peer medians and split without leakage. |
| `src/modeling.py` | Fit and compare multiple classifiers/regressors; save selected model artifacts and metrics. |
| `src/figures.py` | Generate confusion matrix, threshold trade-off, model comparison and feature-importance figures. |
| `src/recommend.py` | Generate the project recommendation from evaluation metrics. |
| `src/bootstrap.py` | Guarded compatibility rebuild using the shipped training matrix if a saved bundle cannot be loaded. |

## Pipeline entry point and tools

- `pipeline/run_all.py` runs ingest, ETL, preparation, modelling, evaluation and dashboard/database output.
- `tools/verify_engines.py` compares the supported ETL engines.
- `tools/build_notebook.py` creates the demonstration notebook from the pipeline modules.
- `tools/make_deploy_folder.py` assembles a lightweight `deploy_repo/` folder for the Streamlit deployment.

## Important maintenance rules

- Do not edit the fitted models or `metrics.json` to make the UI look better.
- Do not add price-derived fields to the classifier's predictors.
- Do not treat advertised availability as occupancy.
- Do not replace `src/core.py` with a second prediction implementation for bulk uploads.
- After code changes, compile Python files and run the bulk-engine smoke test before packaging.
