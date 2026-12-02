
"""Dashboard design system with three accent themes and light/dark appearance modes.

Provides reusable CSS and HTML helpers for the Riga Airbnb Streamlit app.
Keep these public function names stable because app.py imports them.
"""

import html

import altair as alt
import pandas as pd

import config as C


# Three available interface themes.
THEMES = {
    "Midnight Blue": {
        "bg": "#0b1018",
        "panel": "#151d29",
        "panel2": "#1b2635",
        "accent": "#4799f5",
        "accent2": "#78b7ff",
        "text": "#f4f7fb",
        "muted": "#a5b1c2",
        "border": "#293648",
        "soft": "#1d2d43",
    },
    "Ember Orange": {
        "bg": "#0c0d0f",
        "panel": "#181a1d",
        "panel2": "#222529",
        "accent": "#ff8500",
        "accent2": "#ffb14a",
        "text": "#f7f7f5",
        "muted": "#a7a9ad",
        "border": "#34383d",
        "soft": "#392714",
    },
    "Violet Horizon": {
        "bg": "#100d17",
        "panel": "#1b1624",
        "panel2": "#261e32",
        "accent": "#b58ae8",
        "accent2": "#d5b7fa",
        "text": "#f7f3fb",
        "muted": "#b5aabd",
        "border": "#3c304b",
        "soft": "#30213e",
    },
    "Rose Quartz": {
        "bg": "#170e17",
        "panel": "#241725",
        "panel2": "#302034",
        "accent": "#ec4899",
        "accent2": "#f9a8d4",
        "text": "#fff5fa",
        "muted": "#d2b8c8",
        "border": "#50334c",
        "soft": "#40263d",
    },
    "Jade Garden": {
        "bg": "#0d1712",
        "panel": "#16251c",
        "panel2": "#20352a",
        "accent": "#28a879",
        "accent2": "#8ce0b7",
        "text": "#f2fbf5",
        "muted": "#b3cdbf",
        "border": "#345242",
        "soft": "#264333",
    },
    "Coastal Teal": {
        "bg": "#0d171a",
        "panel": "#15262b",
        "panel2": "#1e333a",
        "accent": "#22b8c5",
        "accent2": "#91e7eb",
        "text": "#f1fbfc",
        "muted": "#b4d0d3",
        "border": "#31545b",
        "soft": "#24434b",
    },
}

NAVY = "#0b1018"
BLUE = "#4799f5"
SKY = "#78b7ff"
ICE = "#1d2d43"
INK = "#f4f7fb"

CARD_RADIUS = "8px"


def palette(theme="Midnight Blue", appearance="Dark Mode"):
    """Return semantic surfaces and accessible colors for the selected theme."""
    selected = dict(THEMES.get(theme, THEMES["Midnight Blue"]))

    if str(appearance).lower().startswith("light"):
        light_modes = {
            "Midnight Blue": {
                "panel2": "#eef4fb", "soft": "#e8f1fb",
                "accent_text": "#1e5593", "chart_accent": "#286fbd",
                "chart_accent2": "#1d5eaa", "logo_shadow": "rgba(71,153,245,.22)",
            },
            "Ember Orange": {
                "panel2": "#fff5eb", "soft": "#ffefdf",
                "accent_text": "#914500", "chart_accent": "#ad4f00",
                "chart_accent2": "#ad4f00", "logo_shadow": "rgba(255,133,0,.24)",
            },
            "Violet Horizon": {
                "panel2": "#f5f0fb", "soft": "#efe6f8",
                "accent_text": "#68409b", "chart_accent": "#8050b3",
                "chart_accent2": "#6b3f9e", "logo_shadow": "rgba(181,138,232,.24)",
            },
            "Rose Quartz": {
                "panel2": "#fff0f6", "soft": "#fbe4ef",
                "accent_text": "#9d174d", "chart_accent": "#c02675",
                "chart_accent2": "#9d174d", "logo_shadow": "rgba(236,72,153,.24)",
            },
            "Jade Garden": {
                "panel2": "#effaf3", "soft": "#e0f3e7",
                "accent_text": "#166534", "chart_accent": "#16834b",
                "chart_accent2": "#126b3c", "logo_shadow": "rgba(40,168,121,.24)",
            },
            "Coastal Teal": {
                "panel2": "#edf9fa", "soft": "#ddf2f4",
                "accent_text": "#155e75", "chart_accent": "#0e8290",
                "chart_accent2": "#155e75", "logo_shadow": "rgba(34,184,197,.24)",
            },
        }
        selected.update({
            "bg": "#f5f7fb",
            "panel": "#ffffff",
            "text": "#172b4d",
            "muted": "#526174",
            "border": "#d6deea",
            "chart_label": "#26364a",
            "chart_grid": "#dfe5ed",
            # Brand accents stay true to the selected theme for the logo and controls.
            "logo_text": "#17212b",
            "button_text": "#17212b",
            "positive": "#176b45",
            "negative": "#a52f36",
            "info": "#245c91",
        })
        selected.update(light_modes.get(theme, light_modes["Midnight Blue"]))
    else:
        selected.update({
            "accent_text": selected["accent2"],
            "logo_text": "#08111d",
            "button_text": "#08111d",
            "chart_label": "#f4f7fb",
            "chart_grid": "#334155",
            "chart_accent": selected["accent"],
            "chart_accent2": selected["accent2"],
            "logo_shadow": {
                "Midnight Blue": "rgba(71,153,245,.20)",
                "Ember Orange": "rgba(255,133,0,.22)",
                "Violet Horizon": "rgba(181,138,232,.22)",
                "Rose Quartz": "rgba(236,72,153,.22)",
                "Jade Garden": "rgba(40,168,121,.22)",
                "Coastal Teal": "rgba(34,184,197,.22)",
            }.get(theme, "rgba(71,153,245,.20)"),
            "positive": "#43d392",
            "negative": "#ff8585",
            "info": "#78b7ff",
        })

    # Selected controls remain intentionally dark in both modes. This gives
    # selectboxes, upload dropzones and status callouts a stable surface, so
    # their labels never become dark text on a dark background in Light Mode.
    if str(appearance).lower().startswith("light"):
        selected.update({
            "control_bg": "#1b2838",
            "control_hover": "#2a3b50",
            "control_border": "#465a70",
            "control_text": "#f8fafc",
            "control_muted": "#d0d9e4",
            "alert_bg": "#1b2838",
            "alert_text": "#f8fafc",
        })
    else:
        selected.update({
            "control_bg": selected["panel2"],
            "control_hover": selected["soft"],
            "control_border": selected["border"],
            "control_text": selected["text"],
            "control_muted": selected["muted"],
            "alert_bg": selected["panel2"],
            "alert_text": selected["text"],
        })

    return selected

def inject(st, theme="Midnight Blue", appearance="Dark Mode"):
    """Inject the selected accent and appearance theme into Streamlit.

    The main content receives enough top spacing so the custom navbar
    does not sit underneath Streamlit's fixed header.
    """
    p = palette(theme, appearance)
    is_light = str(appearance).lower().startswith("light")
    color_scheme = "light" if is_light else "dark"
    primary_button_text = p["button_text"]

    css = f"""
    <style>
    :root {{
        color-scheme: {color_scheme};
        --bg: {p['bg']};
        --panel: {p['panel']};
        --panel2: {p['panel2']};
        --accent: {p['accent']};
        --accent2: {p['accent2']};
        --text: {p['text']};
        --muted: {p['muted']};
        --border: {p['border']};
        --soft: {p['soft']};
        --card-radius: {CARD_RADIUS};
        --logo-text: {p["logo_text"]};
        --accent-text: {p["accent_text"]};
        --positive: {p["positive"]};
        --negative: {p["negative"]};
        --info: {p["info"]};
        --control-bg: {p["control_bg"]};
        --control-hover: {p["control_hover"]};
        --control-border: {p["control_border"]};
        --control-text: {p["control_text"]};
        --control-muted: {p["control_muted"]};
        --alert-bg: {p["alert_bg"]};
        --alert-text: {p["alert_text"]};
        /* Streamlit theme tokens: keep native widgets/charts in sync with this selector. */
        --st-primary-color: {p['accent']} !important;
        --st-background-color: {p['bg']} !important;
        --st-secondary-background-color: {p['panel2']} !important;
        --st-text-color: {p['text']} !important;
        --st-link-color: {p['accent']} !important;
        --st-border-color: {p['border']} !important;
        --st-widget-border-color: {p['border']} !important;
        --st-dataframe-border-color: {p['border']} !important;
        --st-dataframe-header-background-color: {p['panel2']} !important;
        --st-dataframe-header-text-color: {p['text']} !important;
        --st-code-background-color: {p['panel2']} !important;
        --st-code-text-color: {p['text']} !important;
        --st-heading-color: {p['text']} !important;
        --st-chart-text-color: {p['chart_label']} !important;
        /* Legacy token names retained for Streamlit versions that still use them. */
        --background-color: {p['bg']} !important;
        --secondary-background-color: {p['panel2']} !important;
        --text-color: {p['text']} !important;
        --primary-color: {p['accent']} !important;
    }}

    /* Re-declare theme variables on Streamlit app roots as well as :root. */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {{
        --st-primary-color: {p['accent']} !important;
        --st-background-color: {p['bg']} !important;
        --st-secondary-background-color: {p['panel2']} !important;
        --st-text-color: {p['text']} !important;
        --st-link-color: {p['accent']} !important;
        --st-border-color: {p['border']} !important;
        --st-widget-border-color: {p['border']} !important;
        --st-dataframe-border-color: {p['border']} !important;
        --st-dataframe-header-background-color: {p['panel2']} !important;
        --st-dataframe-header-text-color: {p['text']} !important;
        --st-code-background-color: {p['panel2']} !important;
        --st-code-text-color: {p['text']} !important;
        --st-heading-color: {p['text']} !important;
        --st-chart-text-color: {p['chart_label']} !important;
        --positive: {p["positive"]};
        --negative: {p["negative"]};
        --info: {p["info"]};
    }}

    /* Main application colors and readable typography */
    html, body, [class*="css"] {{
        font-family: Inter, "Segoe UI", system-ui,
                     -apple-system, Arial, sans-serif;
    }}

    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        background: var(--bg) !important;
        color: var(--text) !important;
    }}

    .stApp {{
        color-scheme: {color_scheme};
    }}

    [data-testid="stMainBlockContainer"] {{
        color: var(--text);
    }}

    /* Keep Streamlit header visible, but visually blend it with the theme */
    header[data-testid="stHeader"],
    [data-testid="stHeader"] {{
        background: var(--bg) !important;
        border-bottom: 1px solid var(--border);
    }}

    [data-testid="stToolbar"] {{
        right: 1rem;
    }}

    /* IMPORTANT: Push content below the fixed Streamlit header.
       This prevents the custom R logo and navbar text from being clipped. */
    .block-container {{
        width: 100%;
        max-width: 1500px;
        padding-top: 4.25rem !important;
        padding-bottom: 3rem !important;
        padding-left: 2rem;
        padding-right: 2rem;
    }}

    /* Sidebar */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"] {{
        background: linear-gradient(
            180deg,
            var(--panel),
            var(--bg)
        ) !important;
        border-right: 1px solid var(--border);
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.1rem;
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color: var(--muted);
    }}

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {{
        color: var(--text);
    }}

    [data-testid="stSidebar"] [role="radiogroup"] {{
        gap: .38rem;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 6px;
        padding: .48rem .6rem;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
        background: var(--soft);
        border-color: var(--border);
    }}

    /* Headings and normal text */
    h1, h2, h3, h4 {{
        color: var(--text) !important;
        letter-spacing: -.02em;
    }}

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] label,
    [data-testid="stMarkdownContainer"] blockquote,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label {{
        color: var(--text) !important;
    }}

    a {{
        color: var(--accent) !important;
    }}

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] *,
    small {{
        color: var(--muted) !important;
    }}

    hr {{
        border-color: var(--border);
    }}

    /* Custom top navbar */
    .topbar {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: .85rem;
        width: 100%;
        min-height: 48px;
        margin: .25rem 0 1.15rem 0;
        padding: .25rem 0 .9rem 0;
        border-bottom: 1px solid var(--border);
        overflow: visible;
    }}

    .brand {{
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: .7rem;
        font-weight: 800;
        font-size: 1.05rem;
        line-height: 1.4;
        color: var(--text);
        overflow: visible;
    }}

    .brand .logo {{
        flex: 0 0 36px;
        width: 36px;
        height: 36px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: var(--logo-text) !important;
        font-size: 1.15rem;
        font-weight: 900;
        background: linear-gradient(
            135deg,
            var(--accent),
            var(--accent2)
        );
        box-shadow: 0 5px 18px {p["logo_shadow"]};
    }}

    .pill {{
        border: 1px solid var(--border);
        background: var(--panel);
        color: var(--muted);
        padding: .35rem .65rem;
        border-radius: 6px;
        font-size: .76rem;
        line-height: 1.4;
        white-space: normal;
    }}

    /* Section heading */
    .section-title {{
        font-size: 1.2rem;
        font-weight: 750;
        color: var(--text);
        margin: 1.5rem 0 .25rem;
    }}

    .section-sub {{
        color: var(--muted);
        font-size: .9rem;
        margin: 0 0 1rem;
    }}

    /* KPI cards */
    .kpis {{
        display: grid;
        grid-template-columns: repeat(
            auto-fit,
            minmax(190px, 1fr)
        );
        gap: 12px;
        margin: .4rem 0 1rem;
    }}

    .kpi {{
        background: linear-gradient(
            145deg,
            var(--panel),
            var(--panel2)
        );
        border: 1px solid var(--border);
        border-radius: var(--card-radius);
        padding: 16px 18px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, .10);
        min-height: 100px;
    }}

    .kpi .v {{
        color: var(--text);
        font-size: 1.75rem;
        line-height: 1.2;
        font-weight: 800;
        letter-spacing: -.035em;
    }}

    .kpi .l {{
        color: var(--muted);
        font-size: .84rem;
        margin-top: .35rem;
    }}

    .kpi .s {{
        color: var(--accent-text);
        font-size: .72rem;
        margin-top: .2rem;
    }}

    /* Reusable information cards */
    .cards {{
        display: grid;
        grid-template-columns: repeat(
            auto-fit,
            minmax(220px, 1fr)
        );
        gap: 14px;
    }}

    .card {{
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: var(--card-radius);
        padding: 18px;
    }}

    .card .num {{
        width: 32px;
        height: 32px;
        border-radius: 6px;
        background: var(--soft);
        color: var(--accent-text);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        margin-bottom: 11px;
    }}

    .card h4 {{
        margin: 0 0 6px;
        color: var(--text);
    }}

    .card p {{
        color: var(--muted);
        margin: 0;
        font-size: .9rem;
    }}

    /* Prediction result banner */
    .result {{
        border-radius: var(--card-radius);
        padding: 18px 20px;
        color: #fff;
        margin: .6rem 0;
        border: 1px solid rgba(255, 255, 255, .12);
    }}

    .result.above {{
        background: linear-gradient(120deg, #6d2a22, #a84421);
    }}

    .result.below {{
        background: linear-gradient(120deg, #11563f, #168267);
    }}

    .result h3 {{
        margin: 0;
        color: #fff !important;
        font-size: 1.35rem;
    }}

    .result small {{
        color: rgba(255, 255, 255, .84) !important;
    }}

    /* Streamlit metric widgets */
    [data-testid="stMetric"] {{
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: var(--card-radius);
        padding: 11px 13px;
    }}

    [data-testid="stMetricLabel"] p {{
        color: var(--muted) !important;
    }}

    [data-testid="stMetricValue"] {{
        color: var(--text) !important;
    }}

    [data-testid="stMetricDelta"] {{
        color: var(--positive) !important;
        background: var(--soft) !important;
        border: 1px solid var(--border);
        border-radius: 6px;
        padding: .12rem .4rem;
        width: fit-content;
        font-weight: 650;
    }}

    [data-testid="stMetricDelta"] svg {{
        fill: currentColor !important;
        color: currentColor !important;
    }}

    /* Tables */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        border: 1px solid var(--border);
        border-radius: var(--card-radius);
        overflow: hidden;
    }}

    /* Form labels */
    .stSelectbox label,
    .stMultiSelect label,
    .stSlider label,
    .stNumberInput label,
    .stTextInput label,
    .stFileUploader label {{
        color: var(--muted) !important;
    }}

    /* Inputs and selection boxes: light surfaces with high-contrast values. */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
    [data-testid="stNumberInput"] [data-baseweb="input"] > div,
    [data-testid="stTextInput"] [data-baseweb="input"] > div,
    [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
    [data-testid="stDateInput"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="base-input"] {{
        background: var(--panel2) !important;
        background-color: var(--panel2) !important;
        border-color: var(--border) !important;
        color: var(--text) !important;
        box-shadow: none !important;
    }}

    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div > div {{
        background: var(--panel2) !important;
        background-color: var(--panel2) !important;
        border-color: var(--border) !important;
    }}

    /* BaseWeb Select and MultiSelect: style the visible shell and every value layer. */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    div[data-baseweb="select"] > div {{
        background: var(--panel2) !important;
        background-color: var(--panel2) !important;
        border-color: var(--border) !important;
    }}

    [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div > div {{
        background: transparent !important;
        background-color: transparent !important;
    }}

    [data-baseweb="select"] span,
    [data-baseweb="select"] input,
    [data-baseweb="select"] [role="combobox"],
    [data-testid="stSelectbox"] [data-baseweb="select"] svg,
    [data-testid="stMultiSelect"] [data-baseweb="select"] svg {{
        color: var(--text) !important;
        fill: var(--muted) !important;
        -webkit-text-fill-color: var(--text) !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stMultiSelect"] [data-baseweb="select"] *,
    [data-testid="stNumberInput"] [data-baseweb="input"] *,
    [data-testid="stTextInput"] [data-baseweb="input"] *,
    [data-testid="stTextArea"] [data-baseweb="textarea"] *,
    [data-testid="stDateInput"] [data-baseweb="input"] *,
    input, textarea,
    [data-baseweb="select"] input,
    [data-baseweb="select"] [role="combobox"] {{
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
    }}

    input::placeholder, textarea::placeholder {{
        color: var(--muted) !important;
        -webkit-text-fill-color: var(--muted) !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectbox"] svg,
    [data-testid="stMultiSelect"] svg,
    [data-testid="stNumberInput"] svg,
    [data-testid="stDateInput"] svg {{
        color: var(--muted) !important;
        fill: var(--muted) !important;
    }}

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [role="listbox"],
    [role="option"] {{
        background: var(--panel) !important;
        color: var(--text) !important;
    }}

    [role="option"] *,
    [data-baseweb="menu"] * {{
        color: var(--text) !important;
    }}

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {{
        background: var(--soft) !important;
    }}

    [data-testid="stNumberInput"] button {{
        background: var(--panel2) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }}

    /* Consistent focus treatment for inputs and selection widgets. */
    [data-baseweb="select"] > div:focus-within,
    [data-baseweb="input"] > div:focus-within,
    [data-baseweb="textarea"] > div:focus-within {{
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 1px var(--accent) !important;
    }}

    [data-testid="stSlider"] [role="slider"],
    [data-testid="stCheckbox"] input:checked,
    [data-testid="stRadio"] input:checked {{
        accent-color: var(--accent) !important;
    }}

    [data-testid="stFileUploader"] section {{
        background: var(--panel2) !important;
        border-color: var(--border) !important;
        color: var(--text) !important;
    }}

    [data-testid="stFileUploader"] section * {{
        color: var(--text) !important;
    }}

    /* Expander, code, and plain-text surfaces follow the selected appearance. */
    [data-testid="stExpander"] details {{
        background: var(--panel) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px;
    }}

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary * {{
        color: var(--text) !important;
    }}

    pre, code,
    [data-testid="stText"] pre,
    [data-testid="stCode"] pre {{
        background: var(--panel2) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }}

    [data-testid="stAltairChart"],
    [data-testid="stVegaLiteChart"] {{
        background: var(--panel) !important;
    }}

    /* Buttons */
    .stButton button,
    .stDownloadButton button {{
        border: 1px solid var(--border);
        border-radius: 6px;
        background: var(--panel2);
        color: var(--text);
        font-weight: 650;
    }}

    .stButton button[kind="primary"] {{
        background: var(--accent) !important;
        color: {primary_button_text} !important;
        border: 0;
    }}

    .stDownloadButton button:hover,
    .stButton button:hover {{
        border-color: var(--accent);
        color: var(--accent-text);
    }}

    /* Progress and alerts */
    [data-testid="stProgressBar"] > div > div {{
        background: var(--accent);
    }}

    [data-testid="stAlert"] {{
        border-radius: 8px;
        background: var(--panel2) !important;
        border: 1px solid var(--border) !important;
        color: var(--text) !important;
    }}

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {{
        color: var(--text) !important;
    }}


    /* Sidebar brand */
    .sidebar-brand {{
        font-size: 1.02rem;
        font-weight: 850;
        letter-spacing: -.02em;
        color: var(--text);
    }}

    .sidebar-caption {{
        font-size: .72rem;
        color: var(--muted);
        letter-spacing: .12em;
        text-transform: uppercase;
        margin: .1rem 0 1rem;
    }}

    .status-dot {{
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #31c48d;
        margin-right: 7px;
    }}

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        background: var(--panel) !important;
    }}

    /* ------------------------------------------------------------------
       Surface-aware contrast layer.
       Form controls, upload dropzones and status notices intentionally use
       a dark surface in BOTH appearance modes, so their text is always light.
       Content cards and expanders continue to use the page's light/dark text.
       ------------------------------------------------------------------ */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
    [data-testid="stNumberInput"] [data-baseweb="input"] > div,
    [data-testid="stTextInput"] [data-baseweb="input"] > div,
    [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
    [data-testid="stDateInput"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="base-input"] {{
        background: var(--control-bg) !important;
        background-color: var(--control-bg) !important;
        border-color: var(--control-border) !important;
        color: var(--control-text) !important;
        box-shadow: none !important;
    }}

    [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stMultiSelect"] [data-baseweb="select"] *,
    [data-testid="stNumberInput"] [data-baseweb="input"] *,
    [data-testid="stTextInput"] [data-baseweb="input"] *,
    [data-testid="stTextArea"] [data-baseweb="textarea"] *,
    [data-testid="stDateInput"] [data-baseweb="input"] *,
    [data-baseweb="select"] input,
    [data-baseweb="select"] [role="combobox"],
    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stDateInput"] input {{
        color: var(--control-text) !important;
        -webkit-text-fill-color: var(--control-text) !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectbox"] svg,
    [data-testid="stMultiSelect"] svg,
    [data-testid="stNumberInput"] svg,
    [data-testid="stDateInput"] svg {{
        color: var(--control-muted) !important;
        fill: var(--control-muted) !important;
    }}

    [data-testid="stNumberInput"] button {{
        background: var(--control-hover) !important;
        color: var(--control-text) !important;
        border-color: var(--control-border) !important;
    }}

    input::placeholder,
    textarea::placeholder {{
        color: var(--control-muted) !important;
        -webkit-text-fill-color: var(--control-muted) !important;
        opacity: 1 !important;
    }}

    /* Dropdown portal is rendered outside the sidebar DOM; force the same
       dark menu surface and readable white option labels in both modes. */
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [role="listbox"] {{
        background: var(--control-bg) !important;
        color: var(--control-text) !important;
        border-color: var(--control-border) !important;
    }}

    [data-baseweb="popover"] *,
    [data-baseweb="menu"] *,
    [role="listbox"] *,
    [role="option"] {{
        color: var(--control-text) !important;
        -webkit-text-fill-color: var(--control-text) !important;
    }}

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {{
        background: var(--control-hover) !important;
    }}

    /* File uploader deliberately remains a dark dropzone in Light Mode.
       Its instructions, file names and browse action therefore stay white. */
    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {{
        background: var(--control-bg) !important;
        background-color: var(--control-bg) !important;
        border: 1px dashed var(--control-border) !important;
        color: var(--control-text) !important;
    }}

    [data-testid="stFileUploader"] section *,
    [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] * {{
        color: var(--control-text) !important;
        -webkit-text-fill-color: var(--control-text) !important;
    }}

    [data-testid="stFileUploader"] section button {{
        background: var(--control-hover) !important;
        border: 1px solid var(--control-border) !important;
        color: var(--control-text) !important;
    }}

    /* Information / warning / success messages are dark status surfaces.
       White text is intentional and remains readable in Light Mode. */
    [data-testid="stAlert"] {{
        background: var(--alert-bg) !important;
        background-color: var(--alert-bg) !important;
        border: 1px solid var(--control-border) !important;
        color: var(--alert-text) !important;
        border-radius: 8px;
    }}

    [data-testid="stAlert"] *,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div,
    [data-testid="stAlert"] a {{
        color: var(--alert-text) !important;
        -webkit-text-fill-color: var(--alert-text) !important;
    }}

    [data-testid="stAlert"] svg {{
        opacity: .95;
    }}

    /* Why this model and other expanders are content surfaces, not controls:
       in Light Mode they stay white with dark readable body text. */
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] {{
        background: var(--panel) !important;
        background-color: var(--panel) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }}

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary *,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] *,
    [data-testid="stExpander"] [data-testid="stText"] * {{
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
    }}

    [data-testid="stExpander"] pre,
    [data-testid="stExpander"] code,
    [data-testid="stText"] pre {{
        background: var(--panel2) !important;
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        border-color: var(--border) !important;
    }}

    /* Theme accent is unchanged by Light/Dark selection; it stays visible on
       the brand mark, navigation highlight, focus ring and chart marks. */
    .brand .logo {{
        color: var(--logo-text) !important;
        background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    }}

    .stButton button:focus-visible,
    .stDownloadButton button:focus-visible,
    [data-baseweb="select"] > div:focus-within,
    [data-baseweb="input"] > div:focus-within,
    [data-baseweb="textarea"] > div:focus-within {{
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px;
    }}

    /* Tablet and mobile adjustments */
    @media (max-width: 760px) {{
        .block-container {{
            padding-top: 3.75rem !important;
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        .topbar {{
            align-items: flex-start;
        }}

        .pill {{
            white-space: normal;
            text-align: left;
        }}

        .kpis {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}

        .kpi .v {{
            font-size: 1.45rem;
        }}
    }}

    @media (max-width: 420px) {{
        .block-container {{
            padding-top: 3.5rem !important;
        }}

        .kpis {{
            grid-template-columns: 1fr 1fr;
            gap: 8px;
        }}

        .kpi {{
            padding: 12px;
        }}

        .kpi .v {{
            font-size: 1.25rem;
        }}

        .brand {{
            font-size: .95rem;
        }}
    }}


    /* ================================================================
       Selectbox compatibility: BaseWeb (older Streamlit) + React Aria
       (newer Streamlit). The current Streamlit selectbox uses a portal
       marked stSelectboxVirtualDropdown, not data-baseweb="popover".
       Controls and their option menus use a consistent dark surface in
       both appearance modes, so every option remains readable.
       ================================================================ */
    [data-testid="stSelectbox"] [role="group"] {{
        display: flex !important;
        align-items: stretch !important;
        min-height: 2.65rem !important;
        background-color: {p['control_bg']} !important;
        border: 1px solid {p['control_border']} !important;
        border-radius: 8px !important;
        color: {p['control_text']} !important;
        box-shadow: none !important;
    }}

    [data-testid="stSelectbox"] input,
    [data-testid="stSelectbox"] input[role="combobox"],
    [data-testid="stSelectbox"] [role="combobox"] {{
        background: transparent !important;
        background-color: transparent !important;
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
        caret-color: {p['control_text']} !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectbox"] input::placeholder {{
        color: {p['control_muted']} !important;
        -webkit-text-fill-color: {p['control_muted']} !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectbox"] button[aria-label="Open"],
    [data-testid="stSelectbox"] button[aria-label="Clear value"] {{
        background: transparent !important;
        color: {p['control_text']} !important;
        border: 0 !important;
        box-shadow: none !important;
    }}

    [data-testid="stSelectbox"] button[aria-label="Open"] svg,
    [data-testid="stSelectbox"] button[aria-label="Clear value"] svg {{
        color: {p['control_muted']} !important;
        fill: {p['control_muted']} !important;
    }}

    /* React Aria selectbox menu (Streamlit 1.59+). These literal colors
       intentionally avoid depending on inheritance through a portal. */
    [data-testid="stSelectboxVirtualDropdown"],
    [data-testid="stSelectboxVirtualDropdown"] > *,
    [data-testid="stSelectboxVirtualDropdown"] [role="listbox"] {{
        background: {p['control_bg']} !important;
        background-color: {p['control_bg']} !important;
        color: {p['control_text']} !important;
        border-color: {p['control_border']} !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectboxVirtualDropdown"] [role="option"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] *,
    [data-testid="stSelectboxVirtualDropdown"] [data-item-hl],
    [data-testid="stSelectboxVirtualDropdown"] [data-testid] {{
        background-color: {p['control_bg']} !important;
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
        opacity: 1 !important;
    }}

    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused] [data-item-hl],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered] [data-item-hl] {{
        background: {p['control_hover']} !important;
        background-color: {p['control_hover']} !important;
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
    }}

    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:focus,
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:focus-visible {{
        outline: 2px solid {p['accent']} !important;
        outline-offset: -2px !important;
    }}

    /* Older BaseWeb and any other React Aria listboxes/popovers. */
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [data-baseweb="menu"] ul,
    [role="listbox"] {{
        background: {p['control_bg']} !important;
        background-color: {p['control_bg']} !important;
        color: {p['control_text']} !important;
        border-color: {p['control_border']} !important;
    }}

    [data-baseweb="popover"] *,
    [data-baseweb="menu"] *,
    [role="listbox"] *,
    [role="option"] {{
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
        opacity: 1 !important;
    }}

    [data-baseweb="menu-item"],
    [role="option"] {{
        background-color: {p['control_bg']} !important;
    }}

    [data-baseweb="menu-item"]:hover,
    [role="option"]:hover,
    [role="option"][aria-selected="true"] {{
        background-color: {p['control_hover']} !important;
    }}

    /* Number, text and date inputs keep the same contrast as selectboxes. */
    [data-testid="stNumberInput"] [data-baseweb="input"] > div,
    [data-testid="stTextInput"] [data-baseweb="input"] > div,
    [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
    [data-testid="stDateInput"] [data-baseweb="input"] > div {{
        background: {p['control_bg']} !important;
        background-color: {p['control_bg']} !important;
        border-color: {p['control_border']} !important;
        color: {p['control_text']} !important;
    }}

    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stDateInput"] input {{
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
        caret-color: {p['control_text']} !important;
    }}

    /* Dark surfaces (inputs, upload area, alerts) use light text. */
    [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploader"] section {{
        background: {p['control_bg']} !important;
        background-color: {p['control_bg']} !important;
        border-color: {p['control_border']} !important;
        color: {p['control_text']} !important;
    }}

    [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stFileUploader"] section * {{
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
    }}

    [data-testid="stAlert"] {{
        background: {p['alert_bg']} !important;
        background-color: {p['alert_bg']} !important;
        border-color: {p['control_border']} !important;
        color: {p['alert_text']} !important;
    }}
    [data-testid="stAlert"] * {{
        color: {p['alert_text']} !important;
        -webkit-text-fill-color: {p['alert_text']} !important;
    }}

    /* The Why-this-model panel is intentionally a dark information surface
       in either mode. White copy is therefore always the correct pairing. */
    [data-testid="stExpander"] details {{
        background: {p['control_bg']} !important;
        background-color: {p['control_bg']} !important;
        border-color: {p['control_border']} !important;
    }}
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary * {{
        color: {p['control_text']} !important;
        -webkit-text-fill-color: {p['control_text']} !important;
    }}

    .rationale-shell {{
        display: grid;
        gap: 1rem;
        margin: .65rem 0 .25rem;
        padding: 1rem;
        background: {p['control_bg']};
        color: {p['control_text']};
        border: 1px solid {p['control_border']};
        border-radius: 10px;
    }}
    .rationale-heading {{
        color: {p['control_text']};
        font-size: 1.05rem;
        font-weight: 800;
        line-height: 1.35;
        margin: 0;
    }}
    .rationale-subtitle {{
        color: {p['control_muted']};
        font-size: .78rem;
        letter-spacing: .02em;
        margin-top: -.55rem;
    }}
    .rationale-section {{
        display: grid;
        gap: .65rem;
        padding: .95rem;
        background: {p['control_hover']};
        border: 1px solid {p['control_border']};
        border-radius: 9px;
    }}
    .rationale-section-title {{
        color: {p['accent2']};
        font-size: .92rem;
        font-weight: 800;
        line-height: 1.35;
        padding-bottom: .55rem;
        border-bottom: 1px solid {p['control_border']};
    }}
    .rationale-items {{
        display: grid;
        grid-template-columns: minmax(0, 1fr);
        gap: .55rem;
    }}
    .rationale-card {{
        position: relative;
        padding: .78rem .9rem;
        background: {p['control_bg']};
        border: 1px solid {p['control_border']};
        border-radius: 8px;
        color: {p['control_text']};
        font-size: .86rem;
        font-weight: 500;
        line-height: 1.58;
        overflow-wrap: anywhere;
    }}
    .rationale-card strong {{
        color: {p['accent2']};
        font-weight: 800;
    }}
    .rationale-card.bullet {{
        padding-left: 2rem;
    }}
    .rationale-card.bullet::before {{
        content: "";
        position: absolute;
        top: 1.22rem;
        left: .9rem;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: {p['accent']};
        box-shadow: 0 0 0 3px {p['control_hover']};
    }}
    .rationale-card.callout {{
        border-left: 4px solid {p['accent']};
        font-weight: 700;
    }}
    .rationale-card.subheading {{
        color: {p['accent2']};
        font-weight: 800;
        background: {p['control_hover']};
        border-style: dashed;
    }}

    /* WHY THESE MODELS is intentionally a dark information panel in BOTH
       appearance modes. The generic expander rule above sets its descendants
       to the page text color with !important, so explicitly override that rule
       for every text node inside the rationale panel. This keeps ALL rationale
       copy white on its dark cards, including headings, subtitles, labels and
       bold emphasis, without changing other expanders or page text. */
    [data-testid="stExpander"] .rationale-shell,
    [data-testid="stExpander"] .rationale-shell *,
    [data-testid="stExpanderDetails"] .rationale-shell,
    [data-testid="stExpanderDetails"] .rationale-shell * {{
        color: #f8fafc !important;
        -webkit-text-fill-color: #f8fafc !important;
    }}

    /* Markdown bullet lists become individual contained rows, rather than
       loose bullets floating on the page. */
    [data-testid="stMarkdownContainer"] ul {{
        list-style: none !important;
        padding-left: 0 !important;
        margin: .55rem 0 .8rem !important;
        display: grid;
        gap: .5rem;
    }}
    [data-testid="stMarkdownContainer"] ul > li {{
        list-style: none !important;
        margin: 0 !important;
        padding: .7rem .85rem !important;
        background: var(--panel) !important;
        border: 1px solid var(--border) !important;
        border-left: 3px solid var(--accent) !important;
        border-radius: 8px !important;
        color: var(--text) !important;
        font-weight: 600;
    }}
    [data-testid="stMarkdownContainer"] ul > li::marker {{
        content: "";
    }}

    /* Improve contrast and emphasis inside pandas-Styler dataframes. */
    [data-testid="stDataFrame"] {{
        border: 1px solid {p['control_border']} !important;
        border-radius: 9px !important;
        overflow: hidden !important;
    }}
    </style>
    """

    # I-inject ang selected color at appearance CSS sa Streamlit app.
    st.markdown(css, unsafe_allow_html=True)



def _chart_frame(values):
    """Normalize a small pandas Series into stable category/value chart data."""
    if isinstance(values, pd.DataFrame):
        if values.shape[1] != 1:
            raise ValueError("Chart helper expects a Series or a one-column DataFrame.")
        values = values.iloc[:, 0]
    if not isinstance(values, pd.Series):
        values = pd.Series(values)

    frame = values.rename_axis("category").rename("value").reset_index()
    frame["category"] = frame["category"].astype(str)
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["value"])
    return frame


def _chart_axis(palette, angle=-45):
    """Shared accessible axis styling for both appearance modes."""
    return alt.Axis(
        labelColor=palette["chart_label"],
        titleColor=palette["text"],
        domainColor=palette["border"],
        tickColor=palette["border"],
        gridColor=palette["chart_grid"],
        gridOpacity=0.8,
        labelFont="Segoe UI",
        titleFont="Segoe UI",
        labelFontSize=11,
        titleFontSize=12,
        labelPadding=7,
        labelAngle=angle,
        labelOverlap="greedy",
    )


def bar_chart(st, values, palette, height=300, color=None):
    """Render a bar chart with explicit app surfaces and readable axis labels."""
    frame = _chart_frame(values)
    if frame.empty:
        st.info("No chart data is available for this selection.")
        return

    chart_color = color or palette["chart_accent"]
    categories = frame["category"].tolist()
    chart = (
        alt.Chart(frame)
        .mark_bar(color=chart_color, cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(
                "category:N",
                sort=categories,
                axis=_chart_axis(palette, angle=-50),
                title=None,
            ),
            y=alt.Y(
                "value:Q",
                axis=_chart_axis(palette, angle=0),
                title=None,
                scale=alt.Scale(zero=True),
            ),
            tooltip=[
                alt.Tooltip("category:N", title="Category"),
                alt.Tooltip("value:Q", title="Value", format=",.2f"),
            ],
        )
        .properties(height=height, background=palette["panel"])
        .configure_view(stroke=None, fill=palette["panel"])
        .configure_axis(
            labelColor=palette["chart_label"],
            titleColor=palette["text"],
            domainColor=palette["border"],
            tickColor=palette["border"],
            gridColor=palette["chart_grid"],
            gridOpacity=0.8,
            labelFont="Segoe UI",
            titleFont="Segoe UI",
            labelFontSize=11,
            titleFontSize=12,
        )
        .configure_axisX(labelAngle=-50, labelAlign="right", grid=False)
        .configure_axisY(grid=True, domain=False)
    )
    st.altair_chart(chart, use_container_width=True, theme=None)


def line_chart(st, values, palette, height=260, color=None):
    """Render a line chart with explicit background, labels, and grid colors."""
    frame = _chart_frame(values)
    if frame.empty:
        st.info("No chart data is available for this selection.")
        return

    chart_color = color or palette["chart_accent"]
    categories = frame["category"].tolist()
    chart = (
        alt.Chart(frame)
        .mark_line(color=chart_color, strokeWidth=2.5, point=True)
        .encode(
            x=alt.X(
                "category:N",
                sort=categories,
                axis=_chart_axis(palette, angle=-45),
                title=None,
            ),
            y=alt.Y(
                "value:Q",
                axis=_chart_axis(palette, angle=0),
                title=None,
            ),
            tooltip=[
                alt.Tooltip("category:N", title="Period"),
                alt.Tooltip("value:Q", title="Value", format=",.2f"),
            ],
        )
        .properties(height=height, background=palette["panel"])
        .configure_view(stroke=None, fill=palette["panel"])
        .configure_axis(
            labelColor=palette["chart_label"],
            titleColor=palette["text"],
            domainColor=palette["border"],
            tickColor=palette["border"],
            gridColor=palette["chart_grid"],
            gridOpacity=0.8,
            labelFont="Segoe UI",
            titleFont="Segoe UI",
            labelFontSize=11,
            titleFontSize=12,
        )
        .configure_axisX(labelAngle=-45, labelOverlap="greedy", grid=False)
        .configure_axisY(grid=True, domain=False)
    )
    st.altair_chart(chart, use_container_width=True, theme=None)

def topbar(subtitle=""):
    """Return the custom application navbar HTML."""
    safe_title = html.escape(str(C.APP_NAME))
    safe_subtitle = html.escape(
        str(subtitle or "Class A · Group 5 · Riga, Latvia")
    )

    return (
        '<div class="topbar">'
        '<div class="brand">'
        '<div class="logo">R</div>'
        f'<span>{safe_title}</span>'
        '</div>'
        f'<span class="pill">{safe_subtitle}</span>'
        '</div>'
    )


def section(title, sub=""):
    """Return a reusable section heading."""
    safe_title = html.escape(str(title))
    safe_sub = html.escape(str(sub))

    return (
        f'<div class="section-title">{safe_title}</div>'
        f'<div class="section-sub">{safe_sub}</div>'
    )


def kpis(items):
    """Build reusable KPI cards from (value, label, detail) tuples."""
    cards = []

    for value, label, detail in items:
        safe_value = html.escape(str(value))
        safe_label = html.escape(str(label))
        safe_detail = html.escape(str(detail))

        cards.append(
            '<div class="kpi">'
            f'<div class="v">{safe_value}</div>'
            f'<div class="l">{safe_label}</div>'
            f'<div class="s">{safe_detail}</div>'
            '</div>'
        )

    return '<div class="kpis">' + ''.join(cards) + '</div>'


def steps(items):
    """Build numbered cards from (title, description) tuples."""
    cards = []

    for index, (title, body) in enumerate(items, start=1):
        safe_title = html.escape(str(title))
        safe_body = html.escape(str(body))

        cards.append(
            '<div class="card">'
            f'<div class="num">{index}</div>'
            f'<h4>{safe_title}</h4>'
            f'<p>{safe_body}</p>'
            '</div>'
        )

    return '<div class="cards">' + ''.join(cards) + '</div>'


def result_banner(above, title, detail):
    """Build the Above / At-below prediction result banner."""
    css_class = "above" if above else "below"
    safe_title = html.escape(str(title))
    safe_detail = html.escape(str(detail))

    return (
        f'<div class="result {css_class}">'
        f'<h3>{safe_title}</h3>'
        f'<small>{safe_detail}</small>'
        '</div>'
    )


def rationale_cards(source_text):
    """Render WHY_THIS_MODEL content as accessible, contained explanation cards.

    The wording stays source-faithful: this helper only groups headings,
    paragraphs, and bullet points into a clearer visual hierarchy.
    """
    import re

    raw_lines = str(source_text or "").splitlines()
    title = "Why these models?"
    subtitle = "Riga Airbnb Price Benchmark · Model-selection rationale"
    sections = []
    section_title = "Project rationale"
    items = []
    paragraph = []

    def flush_paragraph():
        nonlocal paragraph
        text = " ".join(part.strip() for part in paragraph if part.strip()).strip()
        if text:
            items.append(("paragraph", text))
        paragraph = []

    def flush_section():
        flush_paragraph()
        if items:
            sections.append((section_title, list(items)))
            items.clear()

    for raw in raw_lines:
        line = raw.strip()
        if not line or (line and set(line) <= {"=", "-", "_"}):
            flush_paragraph()
            continue

        if not sections and not items and not paragraph and line.upper().startswith("WHY THESE MODELS"):
            title = line
            continue
        if not sections and not items and not paragraph and line.startswith("Riga Airbnb Price Benchmark"):
            subtitle = line
            continue

        heading_match = re.match(r"^(\d+)\.\s+(.+)$", line)
        if heading_match:
            flush_section()
            section_title = heading_match.group(2).strip().title()
            continue

        if line.upper().startswith("THE PROBLEM WE SOLVE:"):
            flush_paragraph()
            items.append(("callout", line))
            continue

        if line.upper().startswith("MODEL "):
            flush_paragraph()
            items.append(("subheading", line))
            continue

        if line.startswith(("* ", "- ", "• ")):
            flush_paragraph()
            items.append(("bullet", line[2:].strip()))
            continue

        detail_match = re.match(
            r"^(Why(?: this one for Riga)?|Models compared|Why a threshold tuned for balanced accuracy|Honest limit|Result|Leakage control|Same inference path|Aggregate outputs):\s*(.*)$",
            line,
            flags=re.IGNORECASE,
        )
        if detail_match:
            flush_paragraph()
            items.append(("detail", f"{detail_match.group(1)}: {detail_match.group(2)}"))
            continue

        paragraph.append(line)

    flush_section()

    parts = [
        '<div class="rationale-shell">',
        f'<div class="rationale-heading">{html.escape(title)}</div>',
        f'<div class="rationale-subtitle">{html.escape(subtitle)}</div>',
    ]
    for heading, section_items in sections:
        parts.append('<section class="rationale-section">')
        parts.append(f'<div class="rationale-section-title">{html.escape(heading)}</div>')
        parts.append('<div class="rationale-items">')
        for kind, text in section_items:
            css_kind = {
                "bullet": "bullet",
                "callout": "callout",
                "subheading": "subheading",
                "detail": "detail",
            }.get(kind, "paragraph")
            escaped = html.escape(text)
            if kind == "detail" and ":" in text:
                label, body = text.split(":", 1)
                escaped = f'<strong>{html.escape(label)}:</strong>{html.escape(body)}'
            parts.append(f'<div class="rationale-card {css_kind}">{escaped}</div>')
        parts.append('</div></section>')
    parts.append('</div>')
    return "".join(parts)


def footer():
    """Return the project footer with safe text and URL escaping."""
    safe_app_name = html.escape(str(C.APP_NAME))
    safe_snapshot = html.escape(str(C.SNAPSHOT_LABEL))
    safe_github_url = html.escape(str(C.GITHUB_URL), quote=True)

    return (
        '<div style="margin-top:2.2rem;'
        'padding:1.1rem 0;'
        'border-top:1px solid var(--border);'
        'color:var(--muted);'
        'font-size:.78rem">'
        f'{safe_app_name} · ITFE3 Final Integrative Project · '
        'Class A, Group 5 · '
        f'<a href="{safe_github_url}" target="_blank" '
        'rel="noopener noreferrer" '
        'style="color:var(--accent-text)">GitHub source</a><br>'
        f'Inside Airbnb snapshot: {safe_snapshot} · '
        'Educational decision support only; not a guarantee '
        'of price, bookings or revenue.'
        '</div>'
    )
