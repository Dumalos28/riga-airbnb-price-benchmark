# Deployment and Safe Update Guide

This is the exact update workflow for the existing Streamlit deployment. Keep the current live deployment available until the new GitHub commit has completed deployment and the app has been smoke-tested.

## 1. Understand the two project folders

- The project root is the **complete development package**: notebook/pipeline code, data folders, tests, full docs, tools and artifacts.
- `deploy_repo/` is the **small deployment package**: Streamlit entry point, `src/`, `config.py`, pinned dependencies, required artifacts, and concise docs. It is the folder whose contents are deployed to Streamlit Community Cloud.

Do not upload the entire raw dataset or the development notebook to Streamlit Cloud unless there is a separate reason to do so.

## 2. Make a backup before replacing anything

1. Close the local Streamlit process with `Ctrl+C`.
2. Duplicate the current project folder. Name the copy `RigaAirbnbBenchmark_backup_2026-11-29`.
3. Do not delete `artifacts/model_bundle.joblib`, `model_clf.pkl`, `model_reg.pkl`, `model_bu.pkl`, `metrics.json`, `riga_airbnb.duckdb` or the `dash_*.csv` files.
4. Keep the existing deployed Streamlit app running while you test the new local files.

## 3. Replace local files safely

1. Extract the updated ZIP to a **new** folder first.
2. Compare the new folder with your backup. Confirm the model artifact files are present.
3. Copy the updated files and folders from the extracted project into your working project, overwriting only files included in the ZIP. Do not copy a blank `artifacts/` folder over the populated one.
4. The updated app files are `app.py`, `config.py`, `src/ui.py`, and `src/bigdata.py`. The package also includes updated docs, tests, `.streamlit/config.toml` and deployment helper files.
5. Open `config.py` and confirm these URLs point to your project's existing public links:

   - `GITHUB_URL = "https://github.com/Dumalos28/riga-airbnb-price-benchmark"`
   - `LIVE_URL = "https://riga-airbnb-price-benchmark.streamlit.app"`

6. Create/activate the virtual environment and install packages as described in `INSTALLATION.md`.
7. Run the syntax and bulk smoke tests:

   ```powershell
   python -m compileall app.py config.py src pipeline tools tests
   python -m unittest discover -s tests -v
   ```

8. Launch locally using `streamlit run app.py`. Check all six sidebar pages, each of the three themes, one Price Check prediction and a small CSV bulk test.

## 4. Rebuild `deploy_repo/`

From the project root:

```powershell
python tools/make_deploy_folder.py
```

This recreates `deploy_repo/` from the updated root project and copies the required saved artifacts and training matrix for the existing compatibility fallback. It also writes the pinned runtime requirements from `artifacts/metrics.json`.

Check that these files exist inside `deploy_repo/` before uploading:

- `app.py`, `config.py`, `requirements.txt`, `PYTHON_VERSION.txt`, `README.md`
- `.streamlit/config.toml`
- `src/core.py`, `src/ui.py`, `src/bigdata.py` and the remaining `src/` modules
- `artifacts/model_bundle.joblib`, `model_clf.pkl`, `model_reg.pkl`, `model_bu.pkl`, `metrics.json`, `training_matrix.csv`
- `artifacts/dash_*.csv` and `artifacts/riga_airbnb.duckdb`
- `docs/` and `WHY_THIS_MODEL.txt`

Do not proceed if one of the three model files or the bundle is missing.

## 5. Update the existing GitHub repository

1. Open <https://github.com/Dumalos28/riga-airbnb-price-benchmark> and sign in to the account with write access.
2. Confirm the repository and its current `main` branch before uploading. Make a branch or create a backup tag if you use Git locally.
3. For the browser upload workflow, replace the repository files with the **contents** of the updated `deploy_repo/` folder (not the folder itself). For a large folder, Git command line is more reliable:

   ```powershell
   cd path\to\updated-project\deploy_repo
   git clone https://github.com/Dumalos28/riga-airbnb-price-benchmark.git temp-repo
   ```

   Alternatively, clone first, then copy the contents of `deploy_repo/` into the cloned repository. The safer recommended command sequence is:

   ```powershell
   git clone https://github.com/Dumalos28/riga-airbnb-price-benchmark.git
   cd riga-airbnb-price-benchmark
   ```

   Copy the contents of the newly generated `deploy_repo/` into this clone, allowing the changed files to replace their older versions. Do not delete the repository's `.git` folder.

4. Inspect the change list. Confirm only expected app, source, dependency, documentation and artifact files are modified. The saved model files should be byte-identical to the originals if no pipeline rebuild was performed.
5. Commit the change:

   ```powershell
   git add .
   git commit -m "Redesign dark dashboard and improve bulk CSV processing"
   git push origin main
   ```

6. Wait for GitHub to show the new commit on `main`. Record its commit hash and date.

If you use GitHub's browser upload instead, upload the changed files and folders from `deploy_repo/`, commit directly to `main` only after checking the file list, and verify the commit appears in the repository history.

## 6. Confirm Streamlit Community Cloud deployment

1. Open <https://share.streamlit.io> and select the existing app `riga-airbnb-price-benchmark`.
2. Confirm its repository is `Dumalos28/riga-airbnb-price-benchmark`, branch is `main`, and main file path is `app.py`.
3. The GitHub push should trigger redeployment. Open **Manage app → Logs** and inspect the build output.
4. Wait until the app reports that it is running. Do not infer success from the GitHub commit alone.
5. Open the live URL in a private/incognito browser window and check:
   - Dashboard loads and displays Accuracy, Precision, Recall and ROC-AUC.
   - Sidebar navigation opens all six pages.
   - Midnight Blue, Ember Orange and Violet Horizon all visibly change the accent palette.
   - Explore Riga filters work.
   - Price Check produces a prediction.
   - Bulk Analysis accepts the template CSV, shows progress and produces downloadable output.
   - Model Evaluation displays the saved comparison tables and figures.
6. If any page fails, use **Manage app → Logs**, restore the prior GitHub commit or revert the failing commit, and keep the original deployment working while you diagnose it.

## 7. Streamlit runtime and upload limits

The deployment package's `PYTHON_VERSION.txt` and `requirements.txt` are generated from the saved model's recorded environment. Use those exact values unless you intentionally test a new compatible environment. Changing scikit-learn, NumPy, pandas or other model libraries can affect serialized-model compatibility.

The app's `.streamlit/config.toml` sets a 2,048 MB Streamlit upload setting, but the actual hosted upload/runtime/memory limits depend on the hosting plan. Do not promise multi-gigabyte uploads will work in the cloud. For multi-gigabyte files, run the application locally and use **CSV already on this computer (local mode)**.

## 8. Rollback

If the update breaks the hosted app:

1. Open the repository's commit history.
2. Revert the dashboard redesign commit, or redeploy the last known-good commit.
3. Confirm Streamlit has restarted and the existing app is healthy.
4. Keep the new source ZIP for local debugging. Do not overwrite the backup folder.

## 9. Remote comparison result for this handoff

The current GitHub `main` head was inspected on 29 November 2026:

- Latest commit: [`3d3c8f9`](https://github.com/Dumalos28/riga-airbnb-price-benchmark/commit/3d3c8f9dec500d224fd07b70e5d49cff7b153533)
- Commit time: 27 November 2026, 02:46:34 UTC
- Commit message: `Update GitHub URL in config.py`

The GitHub deployed copy of `app.py`, `src/ui.py`, `src/bigdata.py`, `src/core.py`, `src/store.py`, `.streamlit/config.toml`, README, deployment guide, requirements and the model/database artifacts matches the corresponding `deploy_repo/` files in the uploaded ZIP by Git blob SHA. The exception is `config.py`: the remote copy has the actual repository URL; the uploaded ZIP copy has `YOUR-USERNAME`. The release ZIP assembled on 29 November is later as a package, but its deployed application code is not newer than GitHub; GitHub has that one configuration correction. The redesign in this updated release is therefore new relative to both the attached ZIP and current GitHub `main`.

This does not prove which commit the live Streamlit service is serving. Confirm Streamlit's repository, branch and main file path in its settings and deployment logs after pushing.
