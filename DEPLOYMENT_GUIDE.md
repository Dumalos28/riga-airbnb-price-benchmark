# Deployment Guide

Use the detailed instructions in [`docs/DEPLOYMENT_GUIDE.md`](docs/DEPLOYMENT_GUIDE.md). This guide preserves the current public deployment, backs up the project before overwriting files, rebuilds the `deploy_repo/` deployment package, updates the existing GitHub repository, checks Streamlit Community Cloud logs, and defines a rollback procedure.

Quick commands from the project root:

```powershell
python -m compileall app.py config.py src pipeline tools tests
python -m unittest discover -s tests -v
python tools/make_deploy_folder.py
```

Do not claim a live deployment succeeded until the Streamlit app logs and browser checks confirm it. Do not replace the saved models as part of a dashboard-only update.
