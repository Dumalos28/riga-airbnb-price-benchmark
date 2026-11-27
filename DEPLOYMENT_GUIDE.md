# DEPLOYMENT GUIDE - put the website online (detailed, step by step)
Class A, Group 5 (Blue) - Riga Airbnb Price Benchmark.  Follow the steps IN ORDER. Do not skip. Total time: about 45 minutes. Everything is free.

---------------------------------------------------------------------------------------------------
## 0. What you are about to do (so you can explain it to the panel)

```
 your laptop ──(1) make_deploy_folder.py──►  deploy_repo/ folder
                                                   │ (2) upload
                                                   ▼
                                             GitHub repository  (stores code + saved models + small data tables)
                                          ┌────────┴─────────┐
                              (3) connect │                  │ (4) connect  [optional]
                                          ▼                  ▼
                              Streamlit Community Cloud     Vercel
                              runs app.py + Python models   public front page + embedded live app
                              = https://<name>.streamlit.app   = https://<name>.vercel.app
```
- The website needs **no raw CSV**. It uses the saved models and the small database/CSV tables in the `artifacts` folder.
- Why not only Vercel? Vercel hosts static pages and short serverless functions. Our app is a Python **Streamlit** server that must keep running, so it runs on Streamlit Community Cloud. Vercel hosts the nice front page that links to it. Both are connected to the same GitHub repository.

---------------------------------------------------------------------------------------------------
## 1. Before you start - checklist
- [ ] The app runs on your laptop (`run_windows.bat`) and you saw the website.
- [ ] You ran `run_pipeline_windows.bat` at least once, so the `artifacts` folder contains `model_bundle.joblib`.
- [ ] You have an email address you can open (for GitHub, Streamlit, Vercel).
- [ ] Internet connection.

---------------------------------------------------------------------------------------------------
## 2. Build the upload folder (on your laptop)
1. Open File Explorer and go to the project folder `ITFE3_Final_A_G5_Riga_app` (the folder that contains `app.py`).
2. Click the **address bar** at the top of File Explorer, type `cmd`, press **Enter**. A black window opens already inside this folder.
3. Type this and press Enter:
   ```
   .venv\Scripts\python.exe tools\make_deploy_folder.py
   ```
4. You should see lines like:
   ```
   deploy_repo ready: 53 files, 9.1 MB  ->  C:\...\deploy_repo
   requirements.txt pinned: ['pandas==...', 'numpy==...', 'scikit-learn==...']
   In Streamlit Cloud > Advanced settings choose Python 3.12
   ```
   **Write down the Python version it prints** (for example 3.12). You will need it in step 5.
   If you see `No saved model yet`, run `run_pipeline_windows.bat` first and repeat.
5. A new folder **`deploy_repo`** now exists inside the project folder. Open it: you must see `app.py`, `config.py`, `requirements.txt`, and the folders `src`, `artifacts`, `.streamlit`, `assets`, `vercel_landing`.
6. (Optional, makes it prettier) Download a free photo of Riga from unsplash.com or pexels.com, rename it exactly `hero.jpg` and copy it into `deploy_repo\assets\`. Remember the photographer's name for the credit. Without a photo the website uses the built-in Riga skyline drawing.

---------------------------------------------------------------------------------------------------
## 3. Create the GitHub account and repository
1. Go to **https://github.com** and click **Sign up**. Fill: email, password, username (for example `jasper-dumalos`), then solve the puzzle and click **Create account**. Open your email, copy the code GitHub sent, paste it. (If you already have an account, click **Sign in**.)
2. At the top right click the **+** icon, then **New repository**.
3. Fill the form exactly like this:

| Field | What to type / choose |
|---|---|
| Owner | your username (already selected) |
| Repository name | `riga-airbnb-price-benchmark` |
| Description | `Riga Airbnb Price Benchmark - ITFE3 Final Project, Class A Group 5 (Blue)` |
| Public / Private | **Public** (required for the free Streamlit and Vercel plans) |
| Add a README file | leave **OFF** |
| Add .gitignore | leave **None** |
| Choose a license | leave **None** |

4. Click the green **Create repository** button.
5. On the new empty page click the blue text **uploading an existing file**.
6. Open the `deploy_repo` folder in File Explorer. Press **Ctrl + A** to select everything inside it (all files AND all folders). **Drag** the selection into the GitHub page where it says "Drag files here". Use Chrome, Edge or Brave.
7. Wait until the list of files finishes loading (a green check or no spinner). You should see about 53 files, including entries starting with `artifacts/`, `src/`, `.streamlit/`.
8. Scroll down to **Commit changes**:
   - first box: `Initial commit`
   - choose **Commit directly to the main branch**
   - click **Commit changes** and wait (about 30-60 seconds).
9. Check the repository page. You must see: `app.py`, `config.py`, `requirements.txt`, `README.md`, and folders `src`, `artifacts`, `.streamlit`, `assets`, `vercel_landing`.
   - If `.streamlit` is missing: click **Add file → Create new file**, type the name `.streamlit/config.toml`, open your local `deploy_repo\.streamlit\config.toml` in Notepad, copy everything, paste it into GitHub and click **Commit changes**.
   - If something else is missing: **Add file → Upload files** and drag that folder in again.
10. Your repository link is `https://github.com/<your-username>/riga-airbnb-price-benchmark`. Copy it; you will use it in step 7.

### Put your real GitHub link inside the app (so the footer link works)
1. In the repository click `config.py`, then the **pencil icon** (Edit this file).
2. Find the line `GITHUB_URL = "https://github.com/YOUR-USERNAME/riga-airbnb-price-benchmark"` and replace `YOUR-USERNAME` with your GitHub username.
3. Click **Commit changes…** then **Commit changes**.

---------------------------------------------------------------------------------------------------
## 4. Deploy the app on Streamlit Community Cloud (this gives you the main public link)
1. Go to **https://share.streamlit.io**. Click **Continue to sign-in** → **Continue with GitHub** → **Authorize Streamlit**.
2. If asked, fill your name/role (anything) and accept.
3. Click **Create app** (top right) → choose **Deploy a public app from GitHub**.
4. Fill the form:

| Field | What to type / choose |
|---|---|
| Repository | choose `<your-username>/riga-airbnb-price-benchmark` (if it is not listed, click the GitHub access link and allow Streamlit to see the repository) |
| Branch | `main` |
| Main file path | `app.py` |
| App URL | type `riga-airbnb-price-benchmark` (if taken, add your initials). Your link becomes `https://riga-airbnb-price-benchmark.streamlit.app` |

5. Click **Advanced settings** (small link under the form):
   - **Python version:** choose the same version you wrote down in step 2.4 (for example 3.12).
   - Leave **Secrets** empty. Click **Save**.
6. Click **Deploy**. A page with logs opens. It says "Your app is in the oven", then installs packages. **Wait 2-6 minutes.**
7. The first start may show **"Preparing the models (first start on a new server can take about a minute)"**. This is normal: if the server has different library versions, it rebuilds the model once from `artifacts/training_matrix.csv`.
8. When the landing page with the Riga skyline and **Get started** appears, the deployment worked. **Copy the link from the browser address bar.** This is your main link (example: `https://riga-airbnb-price-benchmark.streamlit.app`).
9. Test it like a panelist: click **Get started** → open **Overview**, **Explore Riga** (change the filters), **Price check** (click **Check my listing**, move the slider), **Bulk analysis** (download the template, upload it back, click **Analyse the file**), **Models & why**.
10. Useful buttons: bottom-right **Manage app** → see logs, **Reboot app** if it behaves strangely.

---------------------------------------------------------------------------------------------------
## 5. (Optional) Vercel front page - gives you a `.vercel.app` link like your classmates
1. First put the Streamlit link inside the page: in your GitHub repository open `vercel_landing/index.html` → **pencil icon** → near the bottom find
   ```
   const APP_URL = "https://YOUR-APP-NAME.streamlit.app";
   const GITHUB_URL = "https://github.com/YOUR-USERNAME/riga-airbnb-price-benchmark";
   ```
   Replace both with your real links → **Commit changes**.
2. Go to **https://vercel.com** → **Sign Up** → **Continue with GitHub** → authorize. Choose the **Hobby (free)** plan if asked.
3. Click **Add New… → Project**. Under "Import Git Repository" find `riga-airbnb-price-benchmark` and click **Import**. (If it is not shown, click **Adjust GitHub App Permissions** and allow that repository.)
4. Fill the configuration:

| Field | What to choose |
|---|---|
| Project Name | `riga-airbnb-price-benchmark` |
| Framework Preset | **Other** |
| Root Directory | click **Edit** → select `vercel_landing` → **Continue** |
| Build Command / Output Directory / Install Command | leave empty (default) |

5. Click **Deploy**. After about a minute you get `https://riga-airbnb-price-benchmark.vercel.app` (name may differ). Open it: you should see the hero, the **Get started** button (opens the app) and the live app embedded under "Live demo".
6. What to say to the panel: "The front page is on Vercel, the Python models and app run on Streamlit Cloud, the code is on GitHub."

---------------------------------------------------------------------------------------------------
## 6. Put the links everywhere
Write down your three links:
- Streamlit (main): `https://__________.streamlit.app`
- Vercel (front page): `https://__________.vercel.app`
- GitHub: `https://github.com/__________/riga-airbnb-price-benchmark`

Then:
1. In the technical paper, Section 7 (Deployment paragraph) replace `[INSERT YOUR STREAMLIT LINK]`, `[INSERT YOUR VERCEL LINK]`, `[INSERT YOUR GITHUB LINK]`.
2. In the cover sheet (Section 3) fill **Live website** and **Source code (GitHub)**.
3. In `README.md` (first lines) put the Streamlit link.
4. Or send the three links to Claude and ask it to fill the paper and the cover for you.

---------------------------------------------------------------------------------------------------
## 7. Make it easy to find
- On the GitHub repository page click the **gear** next to **About**: fill **Description**, **Website** (your Streamlit link) and **Topics** (`airbnb`, `riga`, `latvia`, `streamlit`, `machine-learning`, `data-science`, `duckdb`) → **Save changes**.
- Search engines need days to index a new site. For the defense, share the **direct link**. A QR code of the link (search "QR code generator") on your desk or slide is a nice touch.

---------------------------------------------------------------------------------------------------
## 8. Before the defense
- Free Streamlit apps **go to sleep** after a period without visitors. **Open your link 10 minutes before you present.** If it says "This app has gone to sleep", click **Yes, get this app back up!** and wait about a minute.
- Keep the local version ready as a backup (`run_windows.bat`). The local and online versions are the same code.
- Do not leave the app open on a slow Wi-Fi: have the local backup ready.
- Prepare 3 sample uploads: the template file, a file of about 20,000 rows, and (for the local demo) a large CSV on the laptop using the **"A large file already on this computer"** option.

---------------------------------------------------------------------------------------------------
## 9. Changing the app later
- Small change: open the file on GitHub → pencil icon → edit → **Commit changes**. Streamlit redeploys by itself in about a minute (Vercel too, if the change is in `vercel_landing`).
- Replace a file: **Add file → Upload files** → drag the new file (same name) → Commit.
- If you re-run the pipeline on your laptop and the numbers change, run `tools\make_deploy_folder.py` again and upload the new `artifacts` and `requirements.txt`.

---------------------------------------------------------------------------------------------------
## 10. If something goes wrong

| What you see | What to do |
|---|---|
| Deploy log: `No matching distribution found` / `Could not find a version that satisfies` | In Streamlit **Advanced settings** choose the Python version printed in step 2.4. If it still fails, open `requirements.txt` on GitHub (pencil) and delete the `==...` part of the line that failed (for example `pandas==3.0.6` → `pandas`). Commit; it redeploys. |
| `ModuleNotFoundError: No module named ...` in the logs | Open `requirements.txt` on GitHub and add the missing package name on a new line. Commit. |
| Page says "The model files could not be loaded" | Check the repository has the `artifacts` folder with `model_bundle.joblib` and `training_matrix.csv`. Upload them again if missing. |
| App stays on "Preparing the models" for more than 5 minutes | Click **Manage app → Reboot app**. If it repeats, send the log text to Claude. |
| GitHub upload shows an error or is very slow | Upload the folders one at a time: first `src`, then `artifacts`, then the rest. Files must be under 25 MB each (the biggest one here is under 5 MB). |
| Vercel page is blank in the "Live demo" box | Streamlit apps can block embedding on some browsers: click the **open it in a new tab** link, or use the **Get started** button. |
| Very large CSV in Bulk analysis online | Free hosting has limited memory. Use the local version and **A large file already on this computer**. |
| You pressed something and the app looks broken | **Manage app → Reboot app**, then reload the page. |

---------------------------------------------------------------------------------------------------
## 11. Backup host if Streamlit Cloud is down: Hugging Face Spaces
1. https://huggingface.co → sign up → **New Space**.
2. **Space name:** `riga-airbnb-price-benchmark`; **SDK:** `Streamlit`; **Visibility:** Public → **Create Space**.
3. Click **Files → Add file → Upload files** and drag the contents of `deploy_repo`.
4. Edit the Space's `README.md` so it starts exactly with:
   ```
   ---
   title: Riga Airbnb Price Benchmark
   sdk: streamlit
   app_file: app.py
   ---
   ```
5. Your link: `https://huggingface.co/spaces/<your-username>/riga-airbnb-price-benchmark`.

---------------------------------------------------------------------------------------------------
## 12. Questions the panel may ask (short answers)
- **Where is the backend?** Python: the models and the inference code (`src/core.py`), served by Streamlit; data is in a DuckDB database and Parquet tables.
- **Is it reproducible?** Yes: `run_windows.bat` locally or the public link online; the pipeline rebuilds everything from the raw files with fixed seeds.
- **Why is the app not on Vercel?** Vercel cannot run a long-running Python Streamlit server; the front page is on Vercel, the Python app on Streamlit Cloud.
- **Does the website use the raw CSV?** No. It uses the saved models and the database/tables created by the pipeline.
