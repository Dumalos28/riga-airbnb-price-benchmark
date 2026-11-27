# Riga Airbnb Price Benchmark
**Predicting Neighbourhood-Relative Airbnb Price Segments in Riga, Latvia** - ITFE3 Final Integrative Project, Class A Group 5 (Blue)

**Live website:** `https://YOUR-APP-NAME.streamlit.app` (put your link here after deploying - see `DEPLOYMENT_GUIDE.md`)

## What it does
- **Classification (assigned):** is a listing priced above or at/below its neighbourhood peers (peer medians from training rows only)?
- **Regression:** annual advertised available nights, built from the full 1.25M-row calendar.
- **Business model:** fair nightly price (benchmark for hosts). Why these models: `WHY_THIS_MODEL.txt`.
- **Website:** landing page with "Get started", dashboard, Explore Riga (interactive filters + map), Price check (with "what if I charge...?"), Bulk analysis (CSV/Excel of any size, chunked), Models & why, About Riga.

## Run locally (Windows)
1. Python 3.10+ -> `setup_windows.bat` (once) -> `run_windows.bat` (http://localhost:8501).
2. Raw data goes in `data/raw/` (September 2026 files, any names, `.csv`/`.csv.gz`). `python pipeline/run_all.py` rebuilds everything.

## Pipeline (CRISP-DM)
`src/ingest.py` -> `src/etl.py` (DuckDB/Parquet or chunked pandas) -> `src/prep.py` -> `src/modeling.py` -> `src/recommend.py` -> `src/store.py` (DuckDB database used by the website). The website reads the database and saved models, **not the raw CSV**.

## Deploy
GitHub + Streamlit Community Cloud (+ optional Vercel front page): `DEPLOYMENT_GUIDE.md`. `python tools/make_deploy_folder.py` builds the folder to upload.

## Folders
`app.py` website · `src/` code · `pipeline/run_all.py` · `tools/` helpers · `artifacts/` saved models, metrics, dashboard tables · `vercel_landing/` static front page · `assets/` optional `hero.jpg`.
