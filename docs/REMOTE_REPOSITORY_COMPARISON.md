# GitHub vs. Uploaded Source ZIP — Comparison Result

Checked on 29 November 2026 using the connected GitHub repository.

Repository: <https://github.com/Dumalos28/riga-airbnb-price-benchmark>  
Default branch: `main`  
Latest commit: [`3d3c8f9`](https://github.com/Dumalos28/riga-airbnb-price-benchmark/commit/3d3c8f9dec500d224fd07b70e5d49cff7b153533)  
Commit time: 27 November 2026, 02:46:34 UTC  
Message: `Update GitHub URL in config.py`

## Exact deployed-file comparisons

The current remote Git tree has matching Git blob SHA values against the uploaded ZIP's `deploy_repo/` copy for:

- `app.py`, `src/ui.py`, `src/bigdata.py`, `src/core.py`, `src/store.py`
- `.streamlit/config.toml`, `README.md`, `DEPLOYMENT_GUIDE.md`, `requirements.txt`
- `artifacts/model_bundle.joblib`, `model_clf.pkl`, `model_reg.pkl`, `model_bu.pkl`
- `artifacts/metrics.json`, `riga_airbnb.duckdb`, `training_matrix.csv`

`config.py` is the only identified difference among those deployment files: GitHub has `https://github.com/Dumalos28/riga-airbnb-price-benchmark`, whereas the uploaded ZIP copy still had `https://github.com/YOUR-USERNAME/riga-airbnb-price-benchmark`.

## Conclusion

The uploaded ZIP was assembled later (29 November), but its deployed app code is not newer than GitHub `main`. GitHub contains the one-line repository URL fix. Neither the ZIP's dashboard code nor GitHub `main` contains the dark dashboard redesign delivered in this release. The three trained models, bundle, evaluation metrics and database remain unchanged in the new release.

The current Streamlit runtime's active commit was not confirmed. Check the Streamlit app's configured repository, branch and main file path and its latest logs after publishing an update.
