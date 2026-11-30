# Installation and Local Run Guide

## 1. What is needed

- Windows 10/11, macOS or Linux.
- Python 3.10 or newer. For the exact deployed model environment, follow `deploy_repo/PYTHON_VERSION.txt` and `deploy_repo/requirements.txt`.
- The project folder containing `app.py`, `config.py`, `src/` and `artifacts/`.
- Internet access to install Python packages for the first setup.

The normal website launch uses the saved model bundle and dashboard tables. It does not require the raw Inside Airbnb files. The raw files are needed only when rebuilding the full pipeline.

## 2. Windows setup

1. Extract the project ZIP to a folder such as `C:\Projects\RigaAirbnbBenchmark`.
2. Open that folder in File Explorer, click the address bar, type `powershell`, then press Enter.
3. Create a virtual environment:

   ```powershell
   py -3.15 -m venv .venv
   ```

4. Activate it:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   If script activation is blocked by policy, do not change system policy just for this project. Use `.venv\Scripts\python.exe` directly in the following commands.

5. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Start the dashboard:

   ```powershell
   streamlit run app.py
   ```

7. Open <http://localhost:8501> in the browser.

## 3. macOS / Linux setup

From a terminal in the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## 4. Data and saved artifacts

The application expects the following in `artifacts/`:

- `model_bundle.joblib` — combined prediction models, preprocessing, thresholds, training peer medians, feature schema, defaults and evaluation metrics.
- `model_clf.pkl`, `model_reg.pkl`, `model_bu.pkl` — individual selected model pipelines.
- `metrics.json` and `compare_*.csv` — saved held-out evaluation results.
- `dash_*.csv` — compact analytics tables used by the dashboard.
- `riga_airbnb.duckdb` — analytical database, when generated with DuckDB.
- `figures/` — static model evaluation figures.

If the model bundle cannot be loaded because the installed scikit-learn environment is incompatible, the app uses the existing guarded fallback in `src/bootstrap.py` and a packaged training matrix. This rebuild is a compatibility fallback only; a normal startup loads the saved models. Do not delete or replace the model files as part of a UI-only update.

## 5. Run the modelling pipeline (only when required)

To reproduce data ingestion, ETL, training and evaluation:

1. Obtain the same source snapshot used by the project (Inside Airbnb, Riga, September 2026).
2. Place the detailed listings, calendar, detailed reviews and neighbourhood files in `data/raw/`.
3. Run:

   ```bash
   python pipeline/run_all.py
   ```

The pipeline detects source files by their content/header. Calendar and review processing uses DuckDB/Parquet when available and chunked pandas as a fallback. Run the pipeline only when intentionally rebuilding the modelling artifacts; dashboard redesign work should not retrain the models.

## 6. Common problems

| Symptom | Check |
|---|---|
| `ModuleNotFoundError` | Confirm the virtual environment is active and `pip install -r requirements.txt` completed. |
| Model load warning/error | Use the pinned packages and Python version documented for the deployed package. Do not casually upgrade scikit-learn or NumPy after model serialization. |
| Missing model bundle | Restore `artifacts/model_bundle.joblib` from the project package. |
| Dashboard page loads but charts are missing | Check that the required `artifacts/dash_*.csv` files are present. |
| Bulk CSV memory is high | Confirm the CSV path uses `src/bigdata.py` chunking; avoid Excel for very large files. |
| Port 8501 is busy | Run `streamlit run app.py --server.port 8502` and open port 8502. |

## 7. Start/stop

Keep the terminal window open while using the local website. Press `Ctrl+C` in that terminal to stop Streamlit.
