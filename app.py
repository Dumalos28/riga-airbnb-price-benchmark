"""Riga Airbnb Price Benchmark — dark analytics workspace.

The application loads the existing saved model bundle and analytical tables. It does not
retrain the three project models during normal use. Run locally with: streamlit run app.py
"""
from __future__ import annotations

import inspect
import json
import math
import shutil
import tempfile
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import pydeck as pdk
from PIL import Image

import config as C
from src import bigdata, store, ui
from src.core import load_bundle, predict, template_frame

st.set_page_config(
    page_title=C.APP_NAME,
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def rerun() -> None:
    rerun_fn = getattr(st, "rerun", None) or getattr(st, "experimental_rerun")
    rerun_fn()


def call_ui_compat(function, *args):
    """Call a UI helper with only the positional arguments its loaded version supports.

    Streamlit Cloud can briefly load app.py and src/ui.py from different
    deployment snapshots. This compatibility wrapper prevents an older UI
    helper signature from crashing the entire app during that refresh window.
    The current three-argument helpers still receive the selected appearance.
    """
    try:
        signature = inspect.signature(function)
    except (TypeError, ValueError):
        return function(*args)

    parameters = tuple(signature.parameters.values())
    accepts_extra = any(
        parameter.kind == inspect.Parameter.VAR_POSITIONAL
        for parameter in parameters
    )
    if accepts_extra:
        return function(*args)

    positional = sum(
        parameter.kind in (
            inspect.Parameter.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
        )
        for parameter in parameters
    )
    return function(*args[:positional])


@st.cache_resource(show_spinner="Loading the saved Riga models...")
def get_bundle() -> dict:
    """Load the submitted models; use the existing guarded rebuild only as a fallback."""
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error", message=".*[Vv]ersion.*")
            return load_bundle()
    except Exception as load_error:
        # Keep the project's existing compatibility fallback. This path is not used when
        # the saved bundle loads successfully, and it uses only the shipped training matrix.
        from src import bootstrap
        if bootstrap.find_matrix() is None:
            raise RuntimeError(
                "The saved model bundle could not be loaded and no fallback training matrix "
                "was found in artifacts/ or data/processed/. Restore the saved model package."
            ) from load_error
        bootstrap.rebuild(lambda *_args: None)
        return load_bundle()


def read_csv_artifact(name: str) -> pd.DataFrame | None:
    path = C.ART / name
    if not path.exists():
        return None
    return pd.read_csv(path)


def read_json_artifact(name: str) -> dict:
    path = C.ART / name
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def kpi_row(items: list[tuple[str, str, str]]) -> None:
    st.markdown(ui.kpis(items), unsafe_allow_html=True)


def render_dataframe(frame: pd.DataFrame, palette: dict) -> None:
    """Render existing tables with the active app appearance colors."""
    styled = (
        frame.style
        .set_properties(**{
            "background-color": palette["panel"],
            "color": palette["text"],
            "border-color": palette["border"],
            "font-weight": "600",
            "font-size": "0.88rem",
        })
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", palette["panel2"]),
                    ("color", palette["text"]),
                    ("border", f"1px solid {palette['border']}"),
                    ("font-weight", "700"),
                ],
            },
            {
                "selector": "td",
                "props": [
                    ("background-color", palette["panel"]),
                    ("color", palette["text"]),
                    ("border", f"1px solid {palette['border']}"),
                ],
            },
            {
                "selector": "tbody tr:hover td",
                "props": [("background-color", palette["soft"])],
            },
        ])
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)


def _hex_rgb(value: str) -> list[int]:
    """Convert a #RRGGBB color into an RGB list for PyDeck."""
    value = str(value).strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Expected a six-digit hex color, received: {value!r}")
    return [int(value[i:i + 2], 16) for i in (0, 2, 4)]


def render_location_map(points: pd.DataFrame, palette: dict, appearance: str) -> None:
    """Render Riga listing points with a basemap that follows the selected mode."""
    valid = points[["latitude", "longitude"]].copy()
    valid["latitude"] = pd.to_numeric(valid["latitude"], errors="coerce")
    valid["longitude"] = pd.to_numeric(valid["longitude"], errors="coerce")
    valid = valid.dropna().head(3000)
    if valid.empty:
        st.info("No valid coordinates are available for the selected records.")
        return

    lat_center = float(valid["latitude"].median())
    lon_center = float(valid["longitude"].median())
    lat_span = float(valid["latitude"].max() - valid["latitude"].min())
    lon_span = float(valid["longitude"].max() - valid["longitude"].min())
    span = max(lat_span, lon_span, 0.02)
    zoom = float(np.clip(12.2 - np.log2(span / 0.05), 9.0, 13.0))

    marker_rgb = _hex_rgb(palette["chart_accent"])
    edge_rgb = [255, 255, 255, 190] if str(appearance).lower().startswith("light") else [8, 17, 29, 190]
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=valid,
        get_position="[longitude, latitude]",
        get_fill_color=marker_rgb + [215],
        get_line_color=edge_rgb,
        get_radius=32,
        radius_min_pixels=2.5,
        radius_max_pixels=7,
        line_width_min_pixels=0.5,
        stroked=True,
        pickable=True,
        auto_highlight=True,
    )
    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=pdk.ViewState(
            latitude=lat_center,
            longitude=lon_center,
            zoom=zoom,
            pitch=0,
            bearing=0,
        ),
        map_style="light" if str(appearance).lower().startswith("light") else "dark",
        tooltip={
            "html": "<b>Listing location</b><br/>Latitude: {latitude}<br/>Longitude: {longitude}",
            "style": {
                "backgroundColor": palette["panel"],
                "color": palette["text"],
                "fontFamily": "Segoe UI, sans-serif",
            },
        },
    )
    st.pydeck_chart(deck, use_container_width=True, height=420)


def _lighten_dark_figure(image: Image.Image, palette: dict) -> Image.Image:
    """Recolor neutral pixels in saved dark Matplotlib figures for Light Mode.

    Saturated data marks are preserved. Dark neutral canvas pixels become the
    light panel, grid/border pixels become the light border, and pale neutral
    text becomes the app's dark text color.
    """
    rgb = np.asarray(image.convert("RGB"), dtype=np.uint8).copy()
    if rgb.size == 0:
        return image

    height, width, _ = rgb.shape
    corner = max(2, min(12, height // 20, width // 20))
    samples = np.concatenate([
        rgb[:corner, :corner].reshape(-1, 3),
        rgb[:corner, -corner:].reshape(-1, 3),
        rgb[-corner:, :corner].reshape(-1, 3),
        rgb[-corner:, -corner:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(samples, axis=0)
    bg_luma = float(np.dot(bg_rgb, [0.2126, 0.7152, 0.0722]))
    if bg_luma >= 135:
        return image

    pixels = rgb.astype(np.float32)
    channel_spread = pixels.max(axis=2) - pixels.min(axis=2)
    neutral = channel_spread <= 34
    luma = np.dot(pixels, np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))

    panel = np.array(_hex_rgb(palette["panel"]), dtype=np.float32)
    border = np.array(_hex_rgb(palette["border"]), dtype=np.float32)
    text_color = np.array(_hex_rgb(palette["text"]), dtype=np.float32)

    # Background / near-black neutral pixels -> the selected light surface.
    background_mask = neutral & (luma <= 43)
    pixels[background_mask] = panel

    # Grid lines, ticks, antialiasing, and neutral labels are recolored along a
    # border-to-text ramp. Strongly colored plot marks remain unchanged.
    detail_mask = neutral & ~background_mask
    t = np.clip((luma - 43.0) / 172.0, 0.0, 1.0)[..., None]
    mapped = border[None, None, :] * (1.0 - t) + text_color[None, None, :] * t
    pixels[detail_mask] = mapped[detail_mask]

    result = np.clip(pixels, 0, 255).astype(np.uint8)
    return Image.fromarray(result, mode="RGB")


def render_model_figure(path: Path, caption: str, palette: dict, appearance: str) -> None:
    """Show saved model-evaluation figures in a theme-aware neutral treatment."""
    with Image.open(path) as source:
        image = source.convert("RGB")
    if str(appearance).lower().startswith("light"):
        image = _lighten_dark_figure(image, palette)
    st.image(image, caption=caption, use_container_width=True)


def show_dashboard(bundle: dict, metrics: dict, audit: dict, palette: dict) -> None:
    clf = metrics["clf"]["winner"]
    cm = np.asarray(metrics["clf"].get("confusion_matrix_winner", [[0, 0], [0, 0]]), dtype=float)
    accuracy = float(np.trace(cm) / cm.sum()) if cm.sum() else float("nan")
    n_test = int(metrics.get("n_test", int(cm.sum())))

    st.markdown("### Welcome back")
    st.caption(f"Riga, Latvia · Inside Airbnb snapshot {C.SNAPSHOT_LABEL} · Model evaluation uses a held-out test set")
    kpi_row([
        (f"{accuracy * 100:.1f}%", "Accuracy", f"{n_test:,} held-out listings"),
        (f"{clf['precision'] * 100:.1f}%", "Precision", "Above-peer predictions that were correct"),
        (f"{clf['recall'] * 100:.1f}%", "Recall", "Above-peer listings correctly identified"),
        (f"{clf['roc_auc'] * 100:.1f}%", "ROC-AUC", "Classifier discrimination score"),
    ])
    st.caption(f"Selected classifier: {bundle['clf_name']} · F1 {clf['f1']:.3f} · Balanced accuracy {clf['bal_acc']:.3f} · Decision threshold {bundle['threshold']:.2f}")

    nb = read_csv_artifact("dash_neighbourhood.csv")
    reviews = read_csv_artifact("dash_reviews_monthly.csv")
    availability = read_csv_artifact("dash_availability_monthly.csv")
    capacity = read_csv_artifact("dash_capacity.csv")

    st.markdown(ui.section("Riga market overview", "Explore the listing mix, advertised prices and calendar availability represented in the submitted snapshot."), unsafe_allow_html=True)
    left, right = st.columns(2, gap="large")
    if nb is not None and not nb.empty:
        nb_top = nb.sort_values("listings", ascending=False).head(10).copy()
        with left:
            st.markdown("**Listings by neighbourhood · Top 10**")
            ui.bar_chart(st, nb_top.set_index("neighbourhood")["listings"], palette, color=palette["chart_accent"], height=300)
        with right:
            nb_price = nb.sort_values("median_price", ascending=False).head(10).copy()
            st.markdown("**Median advertised nightly price · Top 10**")
            ui.bar_chart(st, nb_price.set_index("neighbourhood")["median_price"], palette, color=palette["chart_accent2"], height=300)
    else:
        st.info("Neighbourhood summary table is not present in artifacts/.")

    left, right = st.columns(2, gap="large")
    if reviews is not None and not reviews.empty:
        # The final partial month is intentionally excluded from the monthly series.
        series = reviews.iloc[:-1] if len(reviews) > 2 else reviews
        with left:
            st.markdown("**Review activity by month**")
            ui.line_chart(st, series.set_index("month")["reviews"], palette, color=palette["chart_accent"], height=260)
            st.caption("Reviews are an activity proxy, not a direct count of bookings. The last partial month is omitted.")
    if availability is not None and not availability.empty:
        # Drop incomplete edge months, matching the project's existing dashboard methodology.
        series = availability.iloc[1:-1] if len(availability) > 3 else availability
        with right:
            st.markdown("**Advertised availability rate by month**")
            ui.line_chart(st, series.set_index("month")["avail_rate"], palette, color=palette["chart_accent2"], height=260)
            st.caption("Calendar availability is not occupancy: host blocks and guest bookings are indistinguishable.")

    st.markdown(ui.section("Model performance at a glance", "All three models are evaluated on the same held-out test set. Values below are the saved project results."), unsafe_allow_html=True)
    task_cols = st.columns(3, gap="medium")
    with task_cols[0]:
        st.metric("Price segment classification", bundle["clf_name"], f"F1 {clf['f1']:.3f}")
        st.caption(f"Balanced accuracy {clf['bal_acc']:.3f} · ROC-AUC {clf['roc_auc']:.3f}")
    with task_cols[1]:
        reg = metrics["reg"]["winner"]
        st.metric("Annual available nights", bundle["reg_name"], f"R² {reg['r2']:.3f}")
        st.caption(f"MAE {reg['mae_orig']:.1f} nights · RMSE {reg['rmse']:.1f}")
    with task_cols[2]:
        bu = metrics["bu"]["winner"]
        st.metric("Fair nightly price", bundle["bu_name"], f"R² {bu['r2']:.3f}")
        st.caption(f"MAE ${bu['mae_orig']:.1f} per night")

    if capacity is not None and not capacity.empty:
        st.markdown("**Listing capacity distribution**")
        cap_cols = [c for c in ("capacity_band", "listings") if c in capacity.columns]
        if len(cap_cols) == 2:
            ui.bar_chart(st, capacity.set_index("capacity_band")["listings"], palette, color=palette["chart_accent"], height=200)

    st.markdown(ui.section("Data scale", "The original dataset includes one listing table, a full year of calendar rows and review history."), unsafe_allow_html=True)
    inv = [
        (f"{int(audit.get('listings_rows', 3420)):,}", "Listing rows", "Inside Airbnb detailed listings"),
        (f"{int(audit.get('calendar_rows', 1_248_300)):,}", "Calendar rows", "365-day advertised availability calendar"),
        (f"{int(audit.get('reviews_rows', 189_269)):,}", "Review rows", "Historical review records"),
        (f"{int(metrics.get('n_train', 0) + metrics.get('n_test', 0)):,}", "Modelled listings", "After price eligibility checks"),
    ]
    kpi_row(inv)


def show_explore(palette: dict) -> None:
    st.markdown("### Explore Riga")
    st.caption("Filter the listing-level analytical table. Values update to match the current filters.")
    neighbourhoods, room_types = store.options()
    c1, c2, c3 = st.columns([2, 2, 3])
    selected_nb = c1.selectbox("Neighbourhood", neighbourhoods, key="explore_nb")
    selected_room = c2.selectbox("Room type", room_types, key="explore_room")
    capacity_range = c3.slider("Guest capacity", 1, 16, (1, 16), key="explore_capacity")
    data, source = store.explore(selected_nb, selected_room, capacity_range[0], capacity_range[1])
    st.caption(f"Data source: {source}")
    if data.empty:
        st.warning("No listings match these filters. Widen the guest-capacity range or choose another category.")
        return

    above_rate = float((data.segment == C.LABEL_ABOVE).mean() * 100)
    kpi_row([
        (f"{len(data):,}", "Listings", "Current filters"),
        (f"${data.price.median():.0f}", "Median nightly price", f"Mean ${data.price.mean():.0f}"),
        (f"{above_rate:.1f}%", "Above peer median", "Share of filtered listings"),
        (f"{data.avail_nights.mean():.0f}", "Mean advertised available nights", "Out of 365 days"),
    ])
    left, right = st.columns(2, gap="large")
    with left:
        price_counts, edges = np.histogram(data.price.clip(upper=300), bins=15, range=(0, 300))
        labels = [f"{int(edges[i])}–{int(edges[i + 1])}" for i in range(len(price_counts))]
        st.markdown("**Nightly price distribution · capped at $300 for readability**")
        ui.bar_chart(st, pd.Series(price_counts, index=labels), palette, color=palette["chart_accent"], height=300)
    with right:
        st.markdown("**Listing locations**")
        map_data = data[["latitude", "longitude"]].dropna().head(3000)
        if not map_data.empty:
            render_location_map(
                map_data,
                palette,
                st.session_state.get("appearance_mode", "Dark Mode"),
            )
        else:
            st.info("No valid coordinates are available for the selected records.")
    by_capacity = (
        data.assign(guest_band=data.accommodates.clip(upper=8))
        .groupby("guest_band", as_index=True)
        .agg(listings=("price", "size"), median_price=("price", "median"))
        .round(1)
    )
    st.markdown("**Median price by guest capacity**")
    ui.bar_chart(st, by_capacity["median_price"], palette, color=palette["chart_accent2"], height=240)
    with st.expander("Preview filtered listings"):
        render_dataframe(data.head(500), palette)
    st.caption("This view uses aggregate listing attributes. It does not display host identities.")


def show_price_check(bundle: dict) -> None:
    st.markdown("### Price check")
    st.caption("Describe a property to compare it with similar Riga listings. A price is not required as a model input.")
    cat, defaults = bundle["cat_options"], bundle["defaults"]

    def option_index(options: list, value: str) -> int:
        return options.index(value) if value in options else 0

    row1 = st.columns(3)
    room = row1[0].selectbox("Room type", cat["room_type"], option_index(cat["room_type"], defaults["room_type"]))
    property_type = row1[1].selectbox("Property type", cat["property_type"], option_index(cat["property_type"], defaults["property_type"]))
    neighbourhood = row1[2].selectbox("Neighbourhood", cat["neighbourhood"], option_index(cat["neighbourhood"], defaults["neighbourhood"]))

    row2 = st.columns(4)
    accommodates = row2[0].number_input("Guests", 1, 16, int(defaults["accommodates"]))
    bedrooms = row2[1].number_input("Bedrooms", 0, 10, int(defaults["bedrooms"]))
    beds = row2[2].number_input("Beds", 1, 16, int(max(defaults["beds"], 1)))
    bathrooms = row2[3].number_input("Bathrooms", 0.5, 8.0, float(max(defaults["bathrooms"], 0.5)), step=0.5)

    row3 = st.columns(3)
    amenities_count = row3[0].number_input("Number of amenities", 0, 150, int(defaults["amenities_count"]))
    host_tenure = row3[1].number_input("Host experience (years)", 0.0, 20.0, float(round(defaults["host_tenure_years"], 1)), step=0.5)
    host_listings = row3[2].number_input("Host's total listings", 1, 500, int(defaults["host_listings_count"]))

    flag_cols = st.columns(7)
    amenity_flags = {
        "am_wifi": flag_cols[0].checkbox("Wi-Fi", True),
        "am_ac": flag_cols[1].checkbox("Air conditioning", False),
        "am_kitchen": flag_cols[2].checkbox("Kitchen", True),
        "am_elevator": flag_cols[3].checkbox("Elevator", False),
        "am_parking": flag_cols[4].checkbox("Parking", False),
        "am_washer": flag_cols[5].checkbox("Washer", True),
        "am_workspace": flag_cols[6].checkbox("Workspace", False),
    }

    if st.button("Run price check", type="primary", key="predict_btn"):
        row = {
            "room_type": room, "property_type": property_type, "neighbourhood": neighbourhood,
            "accommodates": accommodates, "bedrooms": bedrooms, "beds": beds, "bathrooms": bathrooms,
            "amenities_count": amenities_count, "host_tenure_years": host_tenure,
            "host_listings_count": host_listings, **{key: int(value) for key, value in amenity_flags.items()},
        }
        output, features, _kind = predict(pd.DataFrame([row]), bundle)
        st.session_state.price_prediction = {"output": output.iloc[0].to_dict(), "features": features.iloc[0].to_dict()}

    if "price_prediction" not in st.session_state:
        st.info("Complete the property details and select **Run price check** to see the model output.")
        return

    output = st.session_state.price_prediction["output"]
    features = st.session_state.price_prediction["features"]
    is_above = output["predicted_segment"] == C.LABEL_ABOVE
    st.markdown(
        ui.result_banner(
            is_above,
            output["predicted_segment"],
            f"Estimated probability of being above peers: {output['probability_above'] * 100:.0f}% · "
            f"threshold {bundle['threshold']:.2f} · peer fallback: {output['peer_rule']}",
        ),
        unsafe_allow_html=True,
    )
    results = st.columns(3)
    results[0].metric("Typical price of comparable listings", f"${output['peer_median_price_usd']:.0f}")
    results[1].metric("Fair nightly price estimate", f"${output['fair_price_usd']:.0f}")
    results[2].metric("Expected advertised availability", f"{output['predicted_available_nights']:.0f} / 365 nights")

    st.markdown("**What-if price comparison**")
    test_price = st.slider("Try a nightly price ($)", 10, 500, int(min(max(output["fair_price_usd"], 10), 500)), key="whatif_price")
    above_peer = test_price > output["peer_median_price_usd"]
    fair_gap = (test_price - output["fair_price_usd"]) / max(output["fair_price_usd"], 1) * 100
    what_if = st.columns(3)
    what_if[0].metric("Position vs peer median", "Above peers" if above_peer else "At/below peers")
    what_if[1].metric("Difference vs fair-price estimate", f"{fair_gap:+.1f}%")
    what_if[2].metric("Difference vs peer median", f"${test_price - output['peer_median_price_usd']:+.0f}")
    if fair_gap > 25:
        st.warning("The proposed price is more than 25% above this model's fair-price estimate. Review the listing's quality and comparable properties.")
    elif fair_gap < -25:
        st.info("The proposed price is more than 25% below this model's fair-price estimate. Review the assumptions before changing a price.")
    else:
        st.success("The proposed price is within 25% of the model's fair-price estimate.")
    out_of_range = [
        name for name in ("accommodates", "bedrooms", "beds", "bathrooms", "amenities_count")
        if not (bundle["bounds"][name][0] <= float(features[name]) <= bundle["bounds"][name][1])
    ]
    if out_of_range:
        st.warning("These inputs are outside the training-data range and should be interpreted cautiously: " + ", ".join(out_of_range))
    st.caption(f"Snapshot: {C.SNAPSHOT_LABEL}. Advertised availability is not confirmed bookings or actual occupancy. The result is a benchmark, not a guarantee.")


def show_bulk_result(result: dict, palette: dict) -> None:
    kpi = result["kpi"]
    perf = result["perf"]
    st.markdown(ui.section("Bulk analysis results", "Predictions and summary statistics accumulated while the input was read in fixed-size chunks."), unsafe_allow_html=True)
    kpi_row([
        (f"{result['rows']:,}", "Rows scored", result["kind"]),
        (f"{kpi['above_share'] * 100:.1f}%", "Predicted above peer median", "Share of processed rows"),
        (f"${kpi['mean_fair_price']:.0f}", "Mean predicted fair nightly price", "Source price units"),
        (f"{kpi['mean_available_nights']:.0f}", "Mean predicted available nights", "Out of 365 days"),
    ])
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Predicted price segments**")
        ui.bar_chart(st, result["seg"].set_index("segment")["rows"], palette, height=260)
    with right:
        st.markdown("**Share predicted above peer median by neighbourhood · Top 15**")
        ui.bar_chart(st, result["nb"].head(15).set_index("neighbourhood")["share_above"], palette, height=260)
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Fair nightly-price distribution**")
        ui.bar_chart(st, result["fair_hist"].set_index("fair_price_band")["rows"], palette, height=260)
    with right:
        st.markdown("**Mean predicted availability by room type**")
        ui.bar_chart(st, result["room"].set_index("room_type")["mean_predicted_available_nights"], palette, height=260)

    if kpi["priced_rows"]:
        st.info(
            f"Listed-price comparison: {kpi['priced_rows']:,} rows included a parseable price. "
            f"Predicted segment and actual peer-relative segment agreed for {kpi['agreement'] * 100:.1f}% of those rows. "
            "This is an in-file consistency check, not a held-out test metric."
        )
    st.markdown("**Preview of scored rows**")
    render_dataframe(result["preview"], PALETTE)

    output_path = Path(result["csv"])
    st.markdown("**Download predictions**")
    st.caption(f"Full scored CSV: {output_path.name} · {output_path.stat().st_size / (1024 * 1024):.1f} MiB")
    parts = result.get("download_parts") or [output_path]
    if len(parts) == 1:
        part_path = Path(parts[0])
        st.download_button(
            "Download scored CSV",
            data=part_path.read_bytes(),
            file_name="riga_scored.csv",
            mime="text/csv",
            key="download_bulk_single",
        )
    else:
        part_names = [Path(path).name for path in parts]
        selected_part = st.selectbox("Choose a CSV part", part_names, key="download_part_select")
        selected_path = Path(parts[part_names.index(selected_part)])
        st.caption(f"{len(parts)} parts were created to keep individual downloads manageable. Each part includes its own header row.")
        st.download_button(
            f"Download {selected_path.name}",
            data=selected_path.read_bytes(),
            file_name=selected_path.name,
            mime="text/csv",
            key="download_bulk_part",
        )

    if result.get("parquet"):
        st.caption(f"Optional Parquet copy saved: {Path(result['parquet']).name}")
    st.caption(
        f"Processing time: {perf['seconds']:.1f} s · {perf['rows_per_second']:,} rows/s · "
        f"chunk size: {perf['chunk_rows']:,} · input: {perf['input_mb']:.1f} MB. "
        "Peak working data is bounded by the current chunk plus summary counters; total runtime and disk use still grow with file size."
    )


def score_file(path: Path) -> dict:
    progress = st.progress(0.0, text="Starting chunked prediction...")
    status = st.empty()
    latest = {"rows": 0, "fraction": 0.0}
    start = time.time()

    def update(state: dict) -> None:
        latest.update(state)
        fraction = float(state.get("fraction", 0.0))
        progress.progress(min(max(fraction, 0.0), 0.99), text=f"Processing CSV · {state.get('rows', 0):,} rows scored")
        elapsed = max(time.time() - start, 0.001)
        rate = state.get("rows", 0) / elapsed
        status.caption(f"Rows scored: {state.get('rows', 0):,} · Processing rate: {rate:,.0f} rows/s · {state.get('message', 'Reading and scoring chunks')}")

    result = bigdata.score_stream(path, BUNDLE, chunk_rows=50_000, progress=update)
    progress.progress(1.0, text=f"Completed · {result['rows']:,} rows scored")
    status.empty()
    result["download_parts"] = bigdata.split_for_download(result["csv"], max_part_mb=80)
    return result


# Load the existing model bundle. This is inference-only under normal operation.
try:
    BUNDLE = get_bundle()
except Exception as exc:
    st.error("The saved model files could not be loaded. Check artifacts/model_bundle.joblib and the pinned library versions.")
    st.exception(exc)
    st.stop()

METRICS = BUNDLE["metrics"]
AUDIT = read_json_artifact("data_audit.json")

# Sidebar navigation, six accent themes, and runtime appearance modes.
with st.sidebar:
    st.markdown('<div class="sidebar-brand">Riga Benchmark</div><div class="sidebar-caption">Analytics workspace · Group 5</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Dashboard", "Explore Riga", "Price Check", "Bulk Analysis", "Model Evaluation", "System Guide"],
        label_visibility="collapsed",
        key="active_page",
    )
    st.markdown("---")
    theme_name = st.selectbox(
        "Dashboard theme",
        list(ui.THEMES.keys()),
        index=0,
        key="dashboard_theme",
        help="Choose an accent palette. All six themes work in both Dark Mode and Light Mode.",
    )
    appearance_mode = st.radio(
        "Appearance mode",
        ["Dark Mode", "Light Mode"],
        horizontal=True,
        key="appearance_mode",
    )
    st.markdown("---")
    st.markdown('<span class="status-dot"></span> Models loaded', unsafe_allow_html=True)
    st.caption(f"Snapshot: {C.SNAPSHOT_LABEL}")
    st.markdown(f"[Open GitHub repository]({C.GITHUB_URL})")

call_ui_compat(ui.inject, st, theme_name, appearance_mode)
PALETTE = call_ui_compat(ui.palette, theme_name, appearance_mode)
st.markdown(ui.topbar(f"{page} · Riga, Latvia"), unsafe_allow_html=True)

if page == "Dashboard":
    show_dashboard(BUNDLE, METRICS, AUDIT, PALETTE)

elif page == "Explore Riga":
    show_explore(PALETTE)

elif page == "Price Check":
    show_price_check(BUNDLE)

elif page == "Bulk Analysis":
    st.markdown("### Bulk analysis")
    st.caption("Upload an Inside Airbnb detailed-listings CSV or a CSV with the model's feature columns. The CSV engine reads and predicts one chunk at a time.")
    st.download_button(
        "Download CSV template",
        data=template_frame(BUNDLE).to_csv(index=False).encode("utf-8"),
        file_name="riga_listing_template.csv",
        mime="text/csv",
        key="bulk_template_download",
    )
    st.info("For very large files, run the app locally and choose the local-file option. A hosted Streamlit app is still subject to its upload, memory, processing-time and session limits.")
    mode = st.radio("Input source", ["Upload a file", "CSV already on this computer (local mode)"], horizontal=True, key="bulk_input_mode")

    if mode == "Upload a file":
        uploaded = st.file_uploader("Choose a CSV, CSV.GZ or Excel file", type=["csv", "gz", "xlsx"], key="bulk_upload")
        if uploaded is not None:
            size_mb = uploaded.size / (1024 * 1024)
            st.caption(f"Selected: {uploaded.name} · {size_mb:.1f} MiB")
            if st.button("Analyse uploaded file", type="primary", key="run_uploaded_bulk"):
                suffix = ".csv.gz" if uploaded.name.lower().endswith(".gz") else ".xlsx" if uploaded.name.lower().endswith(".xlsx") else ".csv"
                temp_root = Path(tempfile.mkdtemp(prefix="riga_bulk_", dir=str(C.ROOT / "outputs") if (C.ROOT / "outputs").exists() else None))
                temp_root.mkdir(parents=True, exist_ok=True)
                input_path = temp_root / f"uploaded{suffix}"
                try:
                    with input_path.open("wb") as target:
                        shutil.copyfileobj(uploaded, target, length=8 * 1024 * 1024)
                    if suffix == ".xlsx":
                        # Excel has no pandas chunk iterator. Reject >200k rows rather than silently truncating.
                        excel_frame = pd.read_excel(input_path, nrows=200_001)
                        if len(excel_frame) > 200_000:
                            raise ValueError("Excel upload exceeds the 200,000-row convenience limit. Save it as CSV to use chunked processing.")
                        csv_path = input_path.with_suffix(".csv")
                        excel_frame.to_csv(csv_path, index=False)
                        input_path = csv_path
                    result = score_file(input_path)
                    st.session_state.bulk_result = result
                    st.success("Bulk analysis completed.")
                except Exception as exc:
                    st.error(f"The file could not be analysed: {exc}")

    else:
        local_path = st.text_input("Full path to a CSV or CSV.GZ file", placeholder=r"C:\data\large_riga_listings.csv", key="bulk_local_path")
        if st.button("Analyse local CSV", type="primary", key="run_local_bulk"):
            source_path = Path(local_path.strip()).expanduser() if local_path.strip() else None
            if source_path is None or not source_path.is_file():
                st.error("That file was not found. Enter a complete path to a CSV or CSV.GZ file on the computer running Streamlit.")
            elif not (source_path.name.lower().endswith(".csv") or source_path.name.lower().endswith(".csv.gz")):
                st.error("Local large-file mode currently accepts .csv and .csv.gz only.")
            else:
                try:
                    result = score_file(source_path)
                    st.session_state.bulk_result = result
                    st.success("Bulk analysis completed.")
                except Exception as exc:
                    st.error(f"The file could not be analysed: {exc}")

    if "bulk_result" in st.session_state:
        show_bulk_result(st.session_state.bulk_result, PALETTE)

elif page == "Model Evaluation":
    st.markdown("### Model evaluation")
    st.caption(f"Held-out test set: {METRICS['n_test']:,} listings · split {METRICS['split']} · decision threshold selected from training-only out-of-fold probabilities.")
    tables = [
        ("Price segment classification", "compare_classification.csv"),
        ("Annual advertised available nights", "compare_regression.csv"),
        ("Business-driven fair nightly price", "compare_bu_price.csv"),
    ]
    for title, filename in tables:
        frame = read_csv_artifact(filename)
        if frame is not None:
            st.markdown(f"**{title}**")
            render_dataframe(frame, PALETTE)
    figure_dir = C.ART / "figures"
    figure_names = ["fig_confusion_matrix.png", "fig_threshold_tradeoff.png", "fig_model_comparison.png", "fig_feature_importance.png"]
    available_figures = [figure_dir / name for name in figure_names if (figure_dir / name).exists()]
    if available_figures:
        cols = st.columns(2)
        for i, image_path in enumerate(available_figures):
            with cols[i % 2]:
                render_model_figure(
                    image_path,
                    image_path.stem.replace("fig_", "").replace("_", " ").title(),
                    PALETTE,
                    st.session_state.get("appearance_mode", "Dark Mode"),
                )
    importance = read_csv_artifact("feature_importance.csv")
    if importance is not None and not importance.empty:
        st.markdown("**Most important model features**")
        ui.bar_chart(st, importance.set_index("feature")["importance"], PALETTE, color=PALETTE["chart_accent"], height=320)
    why_path = C.ROOT / "WHY_THIS_MODEL.txt"
    if why_path.exists():
        with st.expander("Why these three models?", expanded=False, key="why_models_expander"):
            rationale_text = why_path.read_text(encoding="utf-8")
            st.markdown(ui.rationale_cards(rationale_text), unsafe_allow_html=True)

elif page == "System Guide":
    st.markdown("### System guide")
    st.markdown("""
    **Purpose.** The Riga Airbnb Price Benchmark is a decision-support application for comparing listing profiles against Riga market peers. It is an educational project, not an official Airbnb tool.

    **Three saved models.** (1) Classification estimates whether an advertised nightly price is above the local peer median; (2) regression estimates the next 365 days marked available in the calendar; and (3) the business-driven regression estimates a fair nightly price benchmark. The application uses the existing fitted pipelines and does not retrain during ordinary predictions.

    **Data flow.** Inside Airbnb source files → ingestion and staged files → DuckDB / Parquet ETL → one-row-per-listing training matrix → leakage-safe train/test split → model training and evaluation → saved model bundle and analytical tables → Streamlit application.

    **Database.** `artifacts/riga_airbnb.duckdb` stores the app's listing-level and aggregated tables. If DuckDB is unavailable, the application uses the equivalent small CSV tables in `artifacts/`.

    **Bulk file path.** CSV and CSV.GZ are streamed in chunks. Each chunk is transformed by the same inference function as the single-listing price check, scored, appended to the output CSV and folded into running summary counters. Local mode is the preferred route for very large files. Excel is a convenience input, not a chunked multi-gigabyte format.

    **Interpretation limits.** Advertised availability is not occupancy. Model outputs describe statistical patterns in a single September 2026 snapshot and do not guarantee a property's market position, bookings or revenue.
    """)
    st.markdown(ui.section("Project references", "The source notebook and CRISP-DM term paper explain the full modelling process."), unsafe_allow_html=True)
    st.markdown(f"- [Live Streamlit website]({C.LIVE_URL})\n- [GitHub source repository]({C.GITHUB_URL})\n- [Inside Airbnb — Riga](https://insideairbnb.com/riga/)")

st.markdown(ui.footer(), unsafe_allow_html=True)
