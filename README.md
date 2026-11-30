# Riga Airbnb Price Benchmark

**Riga, Latvia · ITFE3 Final Integrative Project · Class A, Group 5 (Blue)**

Live Streamlit application: <https://riga-airbnb-price-benchmark.streamlit.app/>  
GitHub repository: <https://github.com/Dumalos28/riga-airbnb-price-benchmark>

The project is a Streamlit decision-support system that compares an Airbnb listing with comparable Riga listings. It retains the original data pipeline and all three saved model pipelines while adding a dark dashboard, sidebar navigation, three runtime-selectable accent themes, and chunked bulk CSV scoring.

## What the system does

1. **Price segment classification:** estimates whether a listing's advertised nightly price is above or at/below the median for its peer group (neighbourhood, room type and capacity band). Peer reference values are learned from training rows only.
2. **Advertised availability regression:** predicts the number of nights marked available over the next 365 calendar days. This is not confirmed occupancy or bookings.
3. **Business-driven fair-price regression:** estimates a benchmark nightly price from listing characteristics.

The submitted evaluation artifacts report a held-out test set of 577 listings. The selected classifier is Gradient Boosting (balanced accuracy 0.6587, precision 0.6342, recall 0.7465, F1 0.6858, ROC-AUC 0.7476 at threshold 0.42); the selected availability model is Random Forest (R² 0.2449); and the fair-price model is Gradient Boosting (R² 0.5540, MAE $22.5 per night). These are the saved project metrics, not fresh results from the dashboard redesign.

## Updated dashboard

- Dark analytics workspace with sidebar navigation.
- Three selectable themes: Midnight Blue, Ember Orange and Violet Horizon.
- Dashboard KPI cards for accuracy, precision, recall and ROC-AUC, calculated from the saved held-out classification results.
- Riga market analytics, neighbourhood price/listing charts, review activity, advertised availability, and a summary of all three tasks.
- Preserved Explore Riga, Price Check, Model Evaluation and System Guide pages.
- CSV and CSV.GZ bulk prediction in fixed-size chunks, visible progress, row-level prediction output, running aggregates, and downloadable CSV output. Excel remains a convenience input capped at 200,000 rows because pandas does not provide a streaming `read_excel` iterator.

## Run locally

The full pipeline supports Python 3.10 or newer. For the saved web-app model bundle, use the runtime listed in `deploy_repo/PYTHON_VERSION.txt` (currently Python 3.15) and the pinned packages in `deploy_repo/requirements.txt`. On Windows, open a terminal in the project root:

```powershell
py -3.15 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run the environment's executable directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Open <http://localhost:8501>. The model bundle and dashboard tables are already in `artifacts/`; the website does not need the original raw CSV files for ordinary use.

To rebuild the full pipeline from the original September 2026 Inside Airbnb files, place those source files in `data/raw/` and run:

```bash
python pipeline/run_all.py
```

This is a separate modelling workflow. Do not run it merely to change the dashboard UI.

## Project structure

```text
app.py                         Streamlit UI and page routing
config.py                      Project paths, label settings, URLs and snapshot
src/core.py                    Shared inference path for one row and bulk CSVs
src/bigdata.py                 Chunked bulk scoring and download-part creation
src/ui.py                      Dark UI design system and three theme palettes
src/store.py                   DuckDB/CSV analytical data access
src/ingest.py, src/etl.py       Scalable source ingestion and aggregation
src/prep.py, src/features.py   Target construction, feature engineering, leakage controls
src/modeling.py                 Model training and comparison
src/figures.py                  Evaluation figure generation
src/dashboard.py                Dashboard summary-table generation
src/recommend.py                Recommendation output
src/bootstrap.py                Guarded model compatibility rebuild
pipeline/run_all.py             Full reproducible pipeline entry point
tools/                          Deployment and engine verification helpers
artifacts/                      Saved models, metrics, database and compact dashboard tables
data/raw/                       Original input datasets (local pipeline input)
data/processed/                 Staged Parquet/training tables
deploy_repo/                     Small deployment-ready folder for Streamlit Cloud
docs/                            Detailed Markdown manuals and QA report
tests/                           Lightweight bulk-engine smoke test
```

## Documentation

- [Installation and local run](docs/INSTALLATION.md)
- [System explanation and model interpretation](docs/SYSTEM_EXPLANATION.md)
- [Source-code guide](docs/SOURCE_CODE_GUIDE.md)
- [Database and backend](docs/DATABASE_BACKEND.md)
- [Deployment and safe update instructions](docs/DEPLOYMENT_GUIDE.md)
- [Testing and QA report](docs/TESTING_QA.md)
- [GitHub vs. uploaded ZIP comparison](docs/REMOTE_REPOSITORY_COMPARISON.md)

## Important interpretation limits

This project uses one Inside Airbnb snapshot. An advertised price or available date is not a confirmed booking, realized occupancy or revenue. Model estimates describe relationships in the training snapshot and are not guarantees. The source file's monetary unit is shown as `$` in the supplied project documentation; do not treat it as a verified currency conversion.
