# Testing and QA Report

**Package under test:** updated Riga Airbnb Price Benchmark source package  
**QA date:** 29 November 2026  
**Purpose:** verify safe dashboard/source changes without retraining or replacing the saved models.

## 1. Scope

- Source archive and project layout inspection.
- Python syntax compilation for the modified app and core files.
- Chunked CSV and CSV.GZ bulk-engine smoke tests using a deterministic mock inference function.
- Output row preservation, prediction columns, progress callback and download-part behavior.
- Model artifact integrity check (hashes before and after the UI/bulk code changes).
- Documentation and deployment instruction review.

## 2. What was inspected

The handoff included the project cover DOCX, 17-page technical documentation DOCX, defense score sheet DOCX, final pipeline Jupyter notebook, source ZIP and five UI/color inspiration images. The documentation describes the three model targets, the September 2026 Riga dataset, the leakage-safe 80/20 split, held-out metrics, DuckDB/Parquet backend and existing web-app pages. The notebook contains the six pipeline stages and inference example. The UI references were used for the dark card layout, persistent sidebar and blue/orange/violet theme options.

The source ZIP contains the trained bundle and all three individual model files, model-comparison tables, dashboard tables, figures, DuckDB file, pipeline modules, Streamlit app and deployment folder.

## 3. Test results

| Test | Result | Notes |
|---|---|---|
| Python syntax compilation | PASS | `python -m compileall -q app.py config.py src pipeline tools tests` completed without syntax errors. |
| CSV chunk-reader smoke test | PASS | Test-only mock prediction path; verifies output rows/columns and progress completion. |
| CSV.GZ chunk-reader smoke test | PASS | Confirms gzip header detection, chunk reading and final progress completion. |
| Output preview and aggregate checks | PASS | Confirms original input columns and prediction columns are preserved and summary counts match the fixture. |
| Download part splitting | PASS | Forced small split threshold; every part is independently readable with a header. |
| Unsupported input extension | PASS | The bulk engine rejects an `.xlsx` file when the chunked engine is called directly. |
| Saved model artifact hashes | PASS | SHA-256 hashes of the four model files, `metrics.json` and DuckDB database match the original uploaded ZIP. |
| Model retraining during UI change | NOT PERFORMED | Saved models and evaluation metrics are preserved. |
| Live Streamlit UI browser QA | NOT VERIFIED | Requires a running Streamlit environment and interactive browser session. |
| Live Streamlit Cloud deployment QA | NOT VERIFIED | No claim of successful redeployment is made. |
| Remote GitHub-vs-ZIP comparison | PASS | Inspected the current `main` tree and latest commit `3d3c8f9`; deployed source/model artifacts match except `config.py` URL correction. |

The syntax and unit-test commands were executed in the package workspace on 29 November 2026. The three unittest test cases passed. The model hash comparison was performed against the original uploaded ZIP; no model artifact was changed.

## 4. Saved project metrics (not new test results)

The dashboard displays the existing held-out results from `artifacts/metrics.json`:

- Classifier: Gradient Boosting, threshold 0.42, balanced accuracy 0.6587, precision 0.6342, recall 0.7465, F1 0.6858 and ROC-AUC 0.7476.
- Accuracy is derived from the stored confusion matrix `(165 + 215) / 577 = 65.9%`.
- Availability regression: Random Forest, R² 0.2449, MAE 76.3 nights.
- Fair-price regression: Gradient Boosting, R² 0.5540, MAE $22.5 per night.

These metrics are not measurements of dashboard speed, CSV performance, cloud health or new model performance.

## 5. Environment limitation

The available local runtime used Python 3.13.5, pandas 2.2.3, NumPy 2.3.5 and scikit-learn 1.8.0; Streamlit, DuckDB and PyArrow were not installed in that runtime. The saved model bundle records pandas 3.1.1, NumPy 2.5.5, scikit-learn 1.9.1, DuckDB 2.0.1, XGBoost 3.4.1 and Python 3.15.2. Therefore this environment can validate syntax and the isolated chunk engine, but it cannot responsibly certify full app startup or model-bundle compatibility. Use `deploy_repo/requirements.txt` and `deploy_repo/PYTHON_VERSION.txt` for the deployment runtime.

## 7. Remote GitHub comparison

The connected GitHub repository was inspected on 29 November 2026. The default branch is `main`; its latest commit at inspection was [`3d3c8f9`](https://github.com/Dumalos28/riga-airbnb-price-benchmark/commit/3d3c8f9dec500d224fd07b70e5d49cff7b153533), dated 27 November 2026 at 02:46:34 UTC, with message `Update GitHub URL in config.py`.

The deployed-folder files `app.py`, `src/ui.py`, `src/bigdata.py`, `src/core.py`, `src/store.py`, `.streamlit/config.toml`, `README.md`, `DEPLOYMENT_GUIDE.md`, `requirements.txt`, all three individual model files, `model_bundle.joblib`, `metrics.json`, `riga_airbnb.duckdb` and `training_matrix.csv` have matching Git blob SHA-1 values between the current remote tree and the corresponding `deploy_repo/` contents in the uploaded ZIP. The only identified file-content difference among those deployment files is `config.py`: the remote has the real `Dumalos28` repository URL; the uploaded ZIP copy has the `YOUR-USERNAME` placeholder. The original app and UI source were otherwise identical. The remote branch therefore contains the URL fix but does not contain the new dashboard redesign in this release.

This compares the repository's current committed deployment snapshot with the uploaded ZIP. It does not establish the exact source currently running on Streamlit Cloud, because the hosted app could be behind the GitHub branch or could have a different configured branch/file path.

## 8. Deployment safety

The existing public Streamlit URL and GitHub repository are retained in `config.py`. The new source package does not claim that the live app has been updated. The GitHub tree was inspected, but no repository write, push, or Streamlit Cloud deployment was performed. The public Streamlit URL could not be fetched in the current browser verification session. Follow `DEPLOYMENT_GUIDE.md`: back up the repository, run local checks, regenerate `deploy_repo/`, push the update, then verify Streamlit logs and all app pages. Keep the last known-good commit available for rollback.

## 9. Reproduction commands

From the project root:

```bash
python -m compileall app.py config.py src pipeline tools tests
python -m unittest discover -s tests -v
```

For a genuine end-to-end test, launch Streamlit using the pinned deployed environment, test the six pages, make a single Price Check prediction and upload a small CSV template. For a large-file test, use a generated test CSV first and run the local-path mode.
