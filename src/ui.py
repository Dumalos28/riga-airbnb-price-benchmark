
"""Dark dashboard design system with three runtime-selectable accent themes.

Provides reusable CSS and HTML helpers for the Riga Airbnb Streamlit app.
Keep these public function names stable because app.py imports them.
"""

import html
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
}

NAVY = "#0b1018"
BLUE = "#4799f5"
SKY = "#78b7ff"
ICE = "#1d2d43"
INK = "#f4f7fb"

CARD_RADIUS = "8px"


def palette(theme="Midnight Blue"):
    """Return the selected theme palette, with a safe default."""
    return THEMES.get(theme, THEMES["Midnight Blue"])


def inject(st, theme="Midnight Blue"):
    """Inject the selected visual theme into the Streamlit application.

    The main content receives enough top spacing so the custom navbar
    does not sit underneath Streamlit's fixed header.
    """
    p = palette(theme)

    css = f"""
    <style>
    :root {{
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
    }}

    /* Main application colors and readable typography */
    html, body, [class*="css"] {{
        font-family: Inter, "Segoe UI", system-ui,
                     -apple-system, Arial, sans-serif;
    }}

    .stApp {{
        background: var(--bg);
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
    [data-testid="stSidebar"] {{
        background: linear-gradient(
            180deg,
            var(--panel),
            var(--bg)
        );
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
    [data-testid="stMarkdownContainer"] li {{
        color: var(--text);
    }}

    [data-testid="stCaptionContainer"],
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
        color: #08111d;
        font-size: 1.15rem;
        font-weight: 900;
        background: linear-gradient(
            135deg,
            var(--accent),
            var(--accent2)
        );
        box-shadow: 0 5px 18px rgba(71, 153, 245, .16);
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
        color: var(--accent2);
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
        color: var(--accent2);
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

    /* Inputs and selection boxes */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {{
        background: var(--panel2);
        border-color: var(--border);
    }}

    input, textarea {{
        color: var(--text) !important;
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
        background: var(--accent);
        color: #08111d;
        border: 0;
    }}

    .stDownloadButton button:hover,
    .stButton button:hover {{
        border-color: var(--accent);
        color: var(--accent2);
    }}

    /* Progress and alerts */
    [data-testid="stProgressBar"] > div > div {{
        background: var(--accent);
    }}

    [data-testid="stAlert"] {{
        border-radius: 6px;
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
    </style>
    """

    # I-inject ang selected theme CSS sa Streamlit app.
    st.markdown(css, unsafe_allow_html=True)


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
        'style="color:var(--accent2)">GitHub source</a><br>'
        f'Inside Airbnb snapshot: {safe_snapshot} · '
        'Educational decision support only; not a guarantee '
        'of price, bookings or revenue.'
        '</div>'
    )
