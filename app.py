"""Riga Airbnb Price Benchmark - Streamlit web application (Group 5, colour Blue).
Serves the models saved by the pipeline; it never retrains (only a one-time safety rebuild if the server cannot load the saved model).
Run locally:  streamlit run app.py          Deploy: see DEPLOYMENT_GUIDE.md (GitHub -> Streamlit Community Cloud)."""
import json, shutil, tempfile, warnings
from pathlib import Path
import numpy as np, pandas as pd, streamlit as st
import config as C
from src import ui, store, bigdata
from src.core import load_bundle, predict, template_frame

st.set_page_config(page_title=C.APP_NAME, page_icon="🏙️", layout="wide", initial_sidebar_state="collapsed")
ui.inject(st)

def rerun():
    (st.rerun if hasattr(st, "rerun") else st.experimental_rerun)()

@st.cache_resource(show_spinner="Preparing the models (first start on a new server can take about a minute) ...")
def get_bundle():
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error", message=".*[Vv]ersion.*")        # scikit-learn version mismatch -> rebuild once
            return load_bundle()
    except Exception:
        from src import bootstrap
        bootstrap.rebuild(lambda *a: None)
        return load_bundle()

def csv(name):
    p = C.ART / name
    return pd.read_csv(p) if p.exists() else None

def jload(name):
    p = C.ART / name
    return json.loads(p.read_text()) if p.exists() else {}

def blue_bar(series, height=280):
    st.bar_chart(series, color="#1565c0", height=height)

try:
    B = get_bundle()
except Exception as e:
    st.markdown(ui.topbar(), unsafe_allow_html=True)
    st.error("The model files could not be loaded. Run the pipeline first (python pipeline/run_all.py) so it saves the models into the 'artifacts' folder. "
             f"Details: {e}")
    st.stop()
M, AUD = B["metrics"], jload("data_audit.json")
n_list = M["n_train"] + M["n_test"]
rooms = csv("dash_room_type.csv")
if "started" not in st.session_state:
    st.session_state.started = False

# =============================================================================== LANDING PAGE
if not st.session_state.started:
    st.markdown(ui.topbar(), unsafe_allow_html=True)
    st.markdown(ui.hero([(f"{AUD.get('listings_rows', 3420):,}", "Riga listings analysed"), ("1.25M", "calendar nights processed"),
                         ("3", "models: classify · regress · fair price"), ("6+", "algorithms compared")]), unsafe_allow_html=True)
    if st.button("Get started", key="get_started", type="primary"):
        st.session_state.started = True
        rerun()
    st.markdown(ui.section("How it works", "Three steps, no technical knowledge needed."), unsafe_allow_html=True)
    st.markdown(ui.steps([("Describe your listing", "Choose the neighbourhood, room type, capacity and amenities. No price needed."),
                          ("See where you stand", "Get your price segment versus comparable Riga listings, a fair nightly price and expected availability."),
                          ("Analyse a whole portfolio", "Upload a CSV or Excel file of any size and get an automatic dashboard in seconds.")]), unsafe_allow_html=True)
    ent = float(rooms[rooms.room_type == "Entire home/apt"].listings.sum() / max(rooms.listings.sum(), 1)) * 100 if rooms is not None else 0
    st.markdown(ui.section("Why Riga needs price transparency", "Facts from official statistics and the Inside Airbnb data used in this project."), unsafe_allow_html=True)
    st.markdown(ui.kpis([("2.8M", "guests in Latvian tourist accommodation, 2025", "+4.5% vs 2024 (CSB Latvia)"),
                         ("72.1%", "of Riga listings belong to multi-listing hosts", "Inside Airbnb, Riga"),
                         (f"{ent:.0f}%", "of modelled listings are entire homes", f"{n_list:,} listings with a valid price"),
                         (f"{AUD.get('price_missing', 0) / max(AUD.get('listings_rows', 1), 1) * 100:.0f}%", "of listings show no price at all", "so peers are hard to compare")]), unsafe_allow_html=True)
    st.markdown(ui.section("What is inside", "Every model is compared with baselines on a held-out test set."), unsafe_allow_html=True)
    st.markdown(ui.steps([("Price segment (classification)", f"Is a listing above or at/below its peers? {B['clf_name']} reaches balanced accuracy {M['clf']['winner']['bal_acc']:.2f}."),
                          ("Available nights (regression)", f"Expected nights offered over the next 365 days, learned from 1.25M calendar rows ({B['reg_name']})."),
                          ("Fair price (business model)", f"A benchmark nightly price for hosts, typical error about ${M['bu']['winner']['mae_orig']:.0f} ({B['bu_name']}).")]), unsafe_allow_html=True)
    st.markdown(ui.footer(), unsafe_allow_html=True)
    st.stop()

# =============================================================================== APP
top = st.columns([6, 1])
top[0].markdown(ui.topbar(), unsafe_allow_html=True)
if top[1].button("← Home", key="home"):
    st.session_state.started = False
    rerun()
tabs = st.tabs(["Overview", "Explore Riga", "Price check", "Bulk analysis", "Models & why", "About Riga"])

# ------------------------------------------------------------------ OVERVIEW
with tabs[0]:
    st.markdown(ui.kpis([(f"{n_list:,}", "listings modelled", f"{AUD.get('listings_rows', 0):,} in the raw file"),
                         (f"{M['clf']['above_rate_train'] * 100:.0f}%", "priced above their peer median", "assigned label"),
                         (f"{M['clf']['winner']['bal_acc']:.2f}", "classifier balanced accuracy", f"{B['clf_name']} · F1 {M['clf']['winner']['f1']:.2f}"),
                         (f"${M['bu']['winner']['mae_orig']:.0f}", "typical fair-price error / night", B["bu_name"])]), unsafe_allow_html=True)
    nb = csv("dash_neighbourhood.csv"); a, b = st.columns(2)
    if nb is not None:
        top15 = nb.head(15)
        a.markdown("**Listings per neighbourhood (top 15)**"); a.bar_chart(top15.set_index("neighbourhood")["listings"], color="#1565c0")
        b.markdown("**Median nightly price ($) per neighbourhood**"); b.bar_chart(top15.set_index("neighbourhood")["median_price"], color="#42a5f5")
    c, d = st.columns(2); rm, av = csv("dash_reviews_monthly.csv"), csv("dash_availability_monthly.csv")
    if rm is not None and len(rm) > 2: rm = rm.iloc[:-1]            # last month is only partly in the snapshot
    if av is not None and len(av) > 3: av = av.iloc[1:-1]           # first and last calendar months are partial
    if rm is not None:
        c.markdown("**Guest demand: reviews per month (seasonality)**"); c.line_chart(rm.set_index("month")["reviews"], color="#1565c0")
        c.caption("The latest (partial) month is not shown.")
    if av is not None:
        d.markdown("**Share of nights advertised available, by month**"); d.line_chart(av.set_index("month")["avail_rate"], color="#42a5f5")
        d.caption("Availability is not occupancy: host blocks look the same as bookings in the calendar. Partial first and last months are not shown.")
    seg = csv("dash_segment_availability.csv")
    if seg is not None:
        st.markdown("**Price segment versus advertised availability**"); st.dataframe(seg)

# ------------------------------------------------------------------ EXPLORE RIGA
with tabs[1]:
    st.markdown(ui.section("Explore Riga's listings", "Filter by neighbourhood, room type and capacity; every number below updates."), unsafe_allow_html=True)
    nbs, rts = store.options()
    f = st.columns([2, 2, 3])
    sel_nb = f[0].selectbox("Neighbourhood", nbs, key="ex_nb")
    sel_rt = f[1].selectbox("Room type", rts, key="ex_rt")
    caps = f[2].slider("Guests (capacity)", 1, 16, (1, 16), key="ex_cap")
    df, src = store.explore(sel_nb, sel_rt, caps[0], caps[1])
    if df.empty:
        st.info("No listings match these filters. Try a wider capacity range.")
    else:
        share = float((df.segment == C.LABEL_ABOVE).mean()) * 100
        st.markdown(ui.kpis([(f"{len(df):,}", "listings", sel_nb), (f"${df.price.median():.0f}", "median nightly price", f"mean ${df.price.mean():.0f}"),
                             (f"{share:.0f}%", "priced above their peer median", ""), (f"{df.avail_nights.mean():.0f}", "avg nights advertised available / year", "of 365")]), unsafe_allow_html=True)
        l, r = st.columns(2)
        counts, edges = np.histogram(df.price.clip(upper=300), bins=15, range=(0, 300))
        l.markdown("**Price distribution ($, capped at 300)**")
        l.bar_chart(pd.Series(counts, index=[f"{int(edges[i])}-{int(edges[i + 1])}" for i in range(len(counts))]), color="#1565c0")
        r.markdown("**Where they are**"); r.map(df[["latitude", "longitude"]].head(3000))
        bycap = df.assign(guests=df.accommodates.clip(upper=8)).groupby("guests").agg(listings=("price", "size"), median_price=("price", "median")).round(1).reset_index()
        st.markdown("**Median price by capacity**"); st.bar_chart(bycap.set_index("guests")["median_price"], color="#42a5f5", height=220)
    st.caption(f"Served from the {src}. Aggregate listing attributes only; no host identities.")

# ------------------------------------------------------------------ PRICE CHECK
with tabs[2]:
    st.markdown(ui.section("Check a listing", "Describe the property. The model compares it with similar Riga listings."), unsafe_allow_html=True)
    co, dv = B["cat_options"], B["defaults"]
    def idx(opts, v): return opts.index(v) if v in opts else 0
    r1 = st.columns(3)
    room = r1[0].selectbox("Room type", co["room_type"], idx(co["room_type"], dv["room_type"]))
    ptype = r1[1].selectbox("Property type", co["property_type"], idx(co["property_type"], dv["property_type"]))
    nbh = r1[2].selectbox("Neighbourhood", co["neighbourhood"], idx(co["neighbourhood"], dv["neighbourhood"]))
    r2 = st.columns(4)
    acc = r2[0].number_input("Guests (capacity)", 1, 16, int(dv["accommodates"]))
    bed = r2[1].number_input("Bedrooms", 0, 10, int(dv["bedrooms"]))
    beds = r2[2].number_input("Beds", 1, 16, int(max(dv["beds"], 1)))
    bath = r2[3].number_input("Bathrooms", 0.5, 8.0, float(max(dv["bathrooms"], 0.5)), step=0.5)
    r3 = st.columns(3)
    amc = r3[0].number_input("Number of amenities", 0, 150, int(dv["amenities_count"]))
    ten = r3[1].number_input("Host experience (years)", 0.0, 20.0, float(round(dv["host_tenure_years"], 1)), step=0.5)
    hl = r3[2].number_input("Host's total listings", 1, 500, int(dv["host_listings_count"]))
    fl = st.columns(7)
    flags = {"am_wifi": fl[0].checkbox("Wifi", True), "am_ac": fl[1].checkbox("Air conditioning", False), "am_kitchen": fl[2].checkbox("Kitchen", True),
             "am_elevator": fl[3].checkbox("Elevator", False), "am_parking": fl[4].checkbox("Parking", False),
             "am_washer": fl[5].checkbox("Washer", True), "am_workspace": fl[6].checkbox("Workspace", False)}
    if st.button("Check my listing", type="primary", key="predict_btn"):
        row = {"room_type": room, "property_type": ptype, "neighbourhood": nbh, "accommodates": acc, "bedrooms": bed, "beds": beds, "bathrooms": bath,
               "amenities_count": amc, "host_tenure_years": ten, "host_listings_count": hl, **{k: int(v) for k, v in flags.items()}}
        out, X, _ = predict(pd.DataFrame([row]), B)
        st.session_state.pred = {"o": out.iloc[0].to_dict(), "x": X.iloc[0].to_dict()}
    if "pred" in st.session_state:
        o, x = st.session_state.pred["o"], st.session_state.pred["x"]
        is_above = o["predicted_segment"] == C.LABEL_ABOVE
        st.markdown(ui.result_banner(is_above, o["predicted_segment"], f"Probability of being above peers: {o['probability_above'] * 100:.0f}% (decision threshold {B['threshold']:.2f}) "
                                      f"- peers found by {o['peer_rule']}"), unsafe_allow_html=True)
        k = st.columns(3)
        k[0].metric("Typical price of comparable listings", f"${o['peer_median_price_usd']:.0f}")
        k[1].metric("Fair nightly price (model)", f"${o['fair_price_usd']:.0f}")
        k[2].metric("Expected nights available / year", f"{o['predicted_available_nights']:.0f} of 365")
        st.markdown("**What if I charge...?**")
        tp = st.slider("Try a nightly price ($)", 10, 500, int(min(max(o["fair_price_usd"], 10), 500)), key="whatif")
        above_t = tp > o["peer_median_price_usd"]; gap = (tp - o["fair_price_usd"]) / max(o["fair_price_usd"], 1) * 100
        w = st.columns(3)
        w[0].metric("At this price you would be", "Above peers" if above_t else "At/below peers")
        w[1].metric("Versus fair price", f"{gap:+.0f}%")
        w[2].metric("Versus peer median", f"{(tp - o['peer_median_price_usd']):+.0f} $")
        if gap > 25: st.warning("This price is more than 25% above the fair-price benchmark: check that your listing quality justifies it.")
        elif gap < -25: st.info("This price is more than 25% below the benchmark: you may be leaving money on the table.")
        else: st.success("This price is in line with comparable listings.")
        warn = [c for c in ("accommodates", "bedrooms", "beds", "bathrooms", "amenities_count") if not (B["bounds"][c][0] <= float(x[c]) <= B["bounds"][c][1])]
        if warn: st.warning("Some inputs are outside the typical range of the training data (" + ", ".join(warn) + "); treat the result with caution.")
        st.caption(f"Benchmarks from one snapshot ({C.SNAPSHOT_LABEL}). Availability is advertised availability, not bookings. Not a guarantee of price or revenue.")

# ------------------------------------------------------------------ BULK ANALYSIS
def show_bulk(r):
    k = r["kpi"]; p = r["perf"]
    st.markdown(ui.kpis([(f"{r['rows']:,}", "rows scored", f"input type: {r['kind']}"), (f"{k['above_share'] * 100:.0f}%", "predicted above peer median", ""),
                         (f"${k['median_like_fair']:.0f}", "average fair nightly price", ""), (f"{k['mean_avail']:.0f}", "avg predicted available nights / year", "")]), unsafe_allow_html=True)
    a, b = st.columns(2)
    a.markdown("**Predicted segments**"); a.bar_chart(r["seg"].set_index("segment")["rows"], color="#1565c0")
    b.markdown("**Share predicted above-market by neighbourhood (top 15 by rows)**"); b.bar_chart(r["nb"].head(15).set_index("neighbourhood")["share_above"], color="#42a5f5")
    c, d = st.columns(2)
    c.markdown("**Fair price distribution**"); c.bar_chart(r["fair_hist"].set_index("fair_price_band")["rows"], color="#1565c0")
    d.markdown("**Predicted available nights by room type**"); d.bar_chart(r["room"].set_index("room_type")["mean_predicted_available_nights"], color="#42a5f5")
    if k["n_price"]:
        st.markdown(f"**Check against the prices in your file** ({k['n_price']:,} rows with a price): the predicted segment equals the actual peer-relative segment for "
                    f"**{k['agreement'] * 100:.1f}%** of rows.")
    st.markdown("**First rows of the scored file**"); st.dataframe(r["preview"])
    size_mb = r["csv"].stat().st_size / 1e6
    if size_mb <= 150:
        st.download_button("Download scored file (CSV)", open(r["csv"], "rb").read(), "riga_scored.csv", "text/csv", key="dl_bulk")
    else:
        st.info(f"The scored file is large ({size_mb:.0f} MB) and was saved on the server at: {r['csv']}")
    if r["parquet"]:
        st.caption(f"Also stored as Parquet (columnar): {Path(r['parquet']).name}")
    st.caption(f"Processed in {p['seconds']} s ({p['rows_per_second']:,} rows/s) in chunks of {p['chunk_rows']:,} rows from a {p['input_mb']} MB file; memory stays flat because only one chunk is held at a time.")

def run_stream(path):
    bar = st.progress(0.0, text="Scoring ...")
    state = {"n": 0}
    def cb(total):
        state["n"] = total; bar.progress(min(0.99, 0.05 + total / (total + 200_000)), text=f"{total:,} rows scored ...")
    r = bigdata.score_stream(path, B, progress=cb)
    bar.progress(1.0, text=f"Done: {r['rows']:,} rows"); return r

with tabs[3]:
    st.markdown(ui.section("Bulk analysis", "Upload a file with many listings and get an automatic dashboard. Large CSV files are processed in chunks, so size is limited by disk and time, not by memory."), unsafe_allow_html=True)
    st.markdown("Accepted: an **Inside Airbnb detailed listings** file, or simple columns like the template (CSV, CSV.GZ or Excel).")
    st.download_button("Download the template (CSV)", template_frame(B).to_csv(index=False).encode("utf-8"), "riga_listing_template.csv", "text/csv", key="dl_tpl")
    mode = st.radio("Data source", ["Upload a file", "A large file already on this computer (local demo)"], horizontal=True, key="bulk_mode")
    if mode == "Upload a file":
        up = st.file_uploader("Attach file", type=["csv", "gz", "xlsx"], key="bulk_up")
        if up is not None and st.button("Analyse the file", type="primary", key="bulk_go"):
            try:
                tmp = Path(tempfile.mkdtemp()) / ("upload" + (".xlsx" if up.name.lower().endswith(".xlsx") else ".csv.gz" if up.name.lower().endswith(".gz") else ".csv"))
                with open(tmp, "wb") as fh:
                    shutil.copyfileobj(up, fh, 8 * 1024 * 1024)
                if tmp.suffix == ".xlsx":
                    xl = pd.read_excel(tmp).head(200_000); tmp = tmp.with_suffix(".csv"); xl.to_csv(tmp, index=False)
                st.session_state.bulk = run_stream(tmp)
            except Exception as e:
                st.error(f"Could not process this file: {e}")
    else:
        pth = st.text_input("Full path of a CSV / CSV.GZ file (for example C:\\data\\big_listings.csv)", key="bulk_path")
        if pth and st.button("Analyse the file", type="primary", key="bulk_go2"):
            try:
                if not Path(pth).exists(): st.error("That file was not found on this computer.")
                else: st.session_state.bulk = run_stream(pth)
            except Exception as e:
                st.error(f"Could not process this file: {e}")
    if "bulk" in st.session_state:
        show_bulk(st.session_state.bulk)

# ------------------------------------------------------------------ MODELS & WHY
with tabs[4]:
    st.markdown(ui.section("The models and why they were chosen", f"Same {M['n_test']}-listing held-out test set for every model. {M['split']}."), unsafe_allow_html=True)
    for title, fn, note in [("1 · Classification: above or at/below the local peer median (assigned task)", "compare_classification.csv",
                             f"Saved model: {B['clf_name']}, chosen on training cross-validation (balanced accuracy); threshold {B['threshold']:.2f} tuned on training data only."),
                            ("2 · Regression: annual advertised available nights", "compare_regression.csv", f"Saved model: {B['reg_name']}."),
                            ("3 · Business model: fair nightly price (log scale)", "compare_bu_price.csv", f"Saved model: {B['bu_name']}.")]:
        t = csv(fn)
        if t is not None:
            st.markdown(f"**{title}**"); st.dataframe(t); st.caption(note)
    figs = C.ART / "figures"; pics = [figs / "fig_confusion_matrix.png", figs / "fig_threshold_tradeoff.png"]
    cols = st.columns(2)
    for col, pth in zip(cols, pics):
        if pth.exists(): col.image(str(pth))
    imp = csv("feature_importance.csv")
    if imp is not None:
        st.markdown("**Which listing features matter most (tree model)**"); st.bar_chart(imp.set_index("feature")["importance"], color="#1565c0")
    why = C.ROOT / "WHY_THIS_MODEL.txt"
    if why.exists():
        with st.expander("Why these models? The Riga problem and the reasoning (read this first)", expanded=False):
            st.text(why.read_text(encoding="utf-8"))

# ------------------------------------------------------------------ ABOUT
with tabs[5]:
    st.markdown(f"""
### The local problem in Riga
Latvia hosted **2.8 million guests** in tourist accommodation in 2025 (+4.5%), and Riga receives most foreign visitors. Short-term rental platforms are a large and fast-changing part of this market, and the **Tourism Law was amended in 2026** to bring platform-based short-term rentals into the tourist-accommodation rules. In Inside Airbnb's Riga data, **72.1% of listings belong to hosts with several listings**: a professionalised market where a single host is competing against portfolio operators. At the same time **{AUD.get('price_missing', 0) / max(AUD.get('listings_rows', 1), 1) * 100:.0f}% of listings show no price**, so hosts and managers cannot easily see what comparable properties charge. This system gives a transparent, data-driven price benchmark.

### Data
Inside Airbnb, Riga, Latvia, {C.SNAPSHOT_LABEL}: detailed listings, calendar (365 days per listing, 1.25 million rows), reviews and neighbourhoods. Raw files are processed once by the pipeline (DuckDB / Parquet); this web app reads the resulting database and models, **not the raw CSV files**.

### Method (CRISP-DM)
Business understanding, data understanding, preparation (price-derived inputs excluded to prevent leakage), modelling with baselines and no tuning, evaluation on a held-out test set, deployment as this website.

### Limits
One snapshot; advertised prices and availability are not bookings or revenue; benchmarks describe listing profiles, not guarantees; aggregate data only.

### Team
ITFE3 Final Integrative Project · Class A · Group 5 (Blue) · City College of San Fernando, Pampanga.
""")
st.markdown(ui.footer(), unsafe_allow_html=True)
