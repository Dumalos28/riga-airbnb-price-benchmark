"""Design system for the web app: Blue theme (Group 5, colour Blue), hero with an original Riga skyline illustration, cards, footer.
Pure functions that return HTML strings - no Streamlit calls here except inject()."""
import base64
from pathlib import Path
import config as C

NAVY, BLUE, SKY, ICE, INK = "#0a2342", "#1565c0", "#42a5f5", "#eaf3ff", "#10233f"

def skyline_svg():
    """Original stylised Riga skyline: St. Peter's spire, Cathedral dome, Blackheads gable, Freedom Monument, bridge, Daugava river."""
    w, h = 1600, 300
    def windows(x, y, cols, rows, dx=14, dy=18, size=5, op=.55):
        return "".join(f'<rect x="{x + c * dx}" y="{y + r * dy}" width="{size}" height="{size + 3}" rx="1" fill="#ffe9a8" opacity="{op if (c * 7 + r * 3) % 5 else .12}"/>'
                       for c in range(cols) for r in range(rows))
    back = ""
    for x, bw, bh in [(0, 120, 120), (120, 90, 150), (210, 110, 110), (760, 130, 140), (890, 100, 115), (990, 120, 150), (1110, 110, 120), (1220, 90, 135), (1310, 140, 115), (1450, 150, 140)]:
        back += f'<rect x="{x}" y="{h - bh}" width="{bw}" height="{bh}" fill="#16447f" opacity=".75"/>'
    spire = (f'<g fill="#071a33"><rect x="340" y="{h - 135}" width="44" height="135"/>'
             f'<polygon points="340,{h - 135} 362,{h - 175} 384,{h - 135}"/><rect x="354" y="{h - 205}" width="16" height="32"/>'
             f'<polygon points="354,{h - 205} 362,{h - 262} 370,{h - 205}"/><rect x="361" y="{h - 290}" width="2" height="30"/></g>')
    cathedral = (f'<g fill="#071a33"><rect x="470" y="{h - 105}" width="120" height="105"/><path d="M478 {h - 105} A52 52 0 0 1 582 {h - 105} Z"/>'
                 f'<rect x="528" y="{h - 190}" width="4" height="30"/><rect x="520" y="{h - 160}" width="20" height="14"/></g>')
    blackheads = (f'<g fill="#0b2b57"><polygon points="640,{h} 640,{h - 120} 656,{h - 120} 656,{h - 140} 672,{h - 140} 672,{h - 160} 688,{h - 160} 688,{h - 140} 704,{h - 140} 704,{h - 120} 720,{h - 120} 720,{h}"/></g>'
                  f'{windows(646, h - 112, 5, 5, 14, 20, 5, .5)}')
    monument = (f'<g fill="#0a2750"><rect x="1062" y="{h - 40}" width="40" height="40"/><rect x="1074" y="{h - 150}" width="16" height="115"/>'
                f'<polygon points="1076,{h - 150} 1082,{h - 178} 1088,{h - 150}"/><circle cx="1082" cy="{h - 186}" r="4"/></g>')
    bridge = (f'<g stroke="#0a2750" stroke-width="2" fill="none"><line x1="1330" y1="{h - 30}" x2="1330" y2="{h - 200}" stroke-width="5"/>'
              + "".join(f'<line x1="1330" y1="{h - 195 + i * 5}" x2="{1330 - 60 - i * 22}" y2="{h - 30}"/><line x1="1330" y1="{h - 195 + i * 5}" x2="{1330 + 60 + i * 22}" y2="{h - 30}"/>' for i in range(7))
              + f'<line x1="1100" y1="{h - 30}" x2="1600" y2="{h - 30}" stroke-width="5"/></g>')
    nouveau = ""
    for x, bw, bh in [(0, 110, 95), (110, 85, 125), (195, 100, 85), (740, 110, 100), (850, 100, 80), (950, 110, 105), (1180, 95, 90), (1275, 55, 80), (1450, 130, 105)]:
        nouveau += (f'<rect x="{x}" y="{h - bh}" width="{bw}" height="{bh}" fill="#08213f"/>'
                    f'<polygon points="{x},{h - bh} {x + bw / 2},{h - bh - 16} {x + bw},{h - bh}" fill="#08213f"/>'
                    + windows(x + 10, h - bh + 12, max(1, (bw - 18) // 14), max(1, (bh - 22) // 18)))
    river = (f'<path d="M0 {h - 18} Q 200 {h - 30} 400 {h - 18} T 800 {h - 18} T 1200 {h - 18} T 1600 {h - 18} V {h} H 0 Z" fill="#0b3a74" opacity=".9"/>'
             f'<path d="M0 {h - 8} Q 250 {h - 18} 500 {h - 8} T 1000 {h - 8} T 1600 {h - 8} V {h} H 0 Z" fill="#082a56"/>')
    sun = '<circle cx="1210" cy="95" r="150" fill="url(#glow)"/>'
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg" class="skyline">'
            '<defs><radialGradient id="glow"><stop offset="0%" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="100%" stop-color="#ffd27a" stop-opacity="0"/></radialGradient></defs>'
            f'{sun}{back}{spire}{cathedral}{blackheads}{monument}{bridge}{nouveau}{river}</svg>')

def _hero_background():
    p = C.ROOT / "assets" / "hero.jpg"
    if p.exists():
        b64 = base64.b64encode(p.read_bytes()).decode()
        return f"linear-gradient(180deg,rgba(10,35,66,.55),rgba(10,35,66,.82)), url('data:image/jpeg;base64,{b64}') center/cover no-repeat"
    return f"linear-gradient(160deg,{NAVY} 0%,#0f3b78 45%,#2a8fd8 100%)"

CSS = f"""
<style>
:root{{--navy:{NAVY};--blue:{BLUE};--sky:{SKY};--ice:{ICE};--ink:{INK}}}
html, body, [class*="css"]{{font-family:'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif}}
header[data-testid="stHeader"]{{background:transparent}}
.block-container{{padding-top:1rem;max-width:1220px}}
.topbar{{display:flex;align-items:center;justify-content:space-between;padding:10px 4px 14px 4px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:700;color:var(--navy);font-size:1.15rem}}
.brand .logo{{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--blue),var(--sky));display:flex;align-items:center;justify-content:center;color:#fff;font-size:1.05rem}}
.pill{{background:var(--ice);color:var(--blue);padding:4px 12px;border-radius:999px;font-size:.78rem;font-weight:600}}
.hero{{position:relative;overflow:hidden;border-radius:22px;min-height:470px;background:{_hero_background()};color:#fff;padding:54px 56px 150px 56px;box-shadow:0 18px 48px rgba(10,35,66,.28)}}
.hero .skyline{{position:absolute;left:0;bottom:0;width:100%;height:46%;pointer-events:none;z-index:0}}
.hero .eyebrow,.hero h1,.hero p.lead,.hero .chips{{position:relative;z-index:2}}
.hero .eyebrow{{display:inline-block;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);padding:5px 14px;border-radius:999px;font-size:.82rem;letter-spacing:.04em;margin-bottom:18px}}
.hero h1{{position:relative;font-size:3.1rem;line-height:1.08;margin:0 0 14px 0;max-width:760px;color:#fff;font-weight:800;letter-spacing:-.02em}}
.hero p.lead{{position:relative;font-size:1.15rem;max-width:640px;opacity:.94;margin:0 0 6px 0}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;position:relative}}
.chip{{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:8px 14px;font-size:.86rem;backdrop-filter:blur(4px)}}
.chip b{{display:block;font-size:1.2rem}}
.st-key-get_started{{margin-top:-96px;position:relative;z-index:6;padding-left:56px}}
.st-key-get_started button,.st-key-get_started button[kind="primary"],.st-key-get_started button[kind="secondary"]{{background:#fff !important;color:#1565c0 !important;border:0 !important;border-radius:999px;padding:.85rem 2.3rem;font-size:1.08rem;font-weight:700;box-shadow:0 10px 26px rgba(0,0,0,.28)}}
.st-key-get_started button *{{color:#1565c0 !important;font-weight:700}}
.st-key-get_started button:hover{{background:#eaf3ff !important;transform:translateY(-1px)}}
.section-title{{font-size:1.6rem;font-weight:800;color:var(--navy);margin:34px 0 4px 0;letter-spacing:-.01em}}
.section-sub{{color:#516079;margin-bottom:16px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}}
.card{{background:#fff;border:1px solid #dbe6f5;border-radius:16px;padding:20px 22px;box-shadow:0 4px 16px rgba(10,35,66,.06)}}
.card .num{{width:36px;height:36px;border-radius:50%;background:var(--blue);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;margin-bottom:10px}}
.card h4{{margin:0 0 6px 0;color:var(--navy)}} .card p{{margin:0;color:#516079;font-size:.95rem}}
.kpi{{background:linear-gradient(180deg,#fff,var(--ice));border:1px solid #cfe0f6;border-radius:16px;padding:16px 18px}}
.kpi .v{{font-size:1.9rem;font-weight:800;color:var(--blue);line-height:1.1}}
.kpi .l{{color:#516079;font-size:.85rem;margin-top:2px}} .kpi .s{{color:#7a8aa6;font-size:.76rem}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:6px 0 16px 0}}
.result{{border-radius:18px;padding:22px 26px;color:#fff;margin:10px 0}}
.result.above{{background:linear-gradient(135deg,#b3261e,#e8590c)}} .result.below{{background:linear-gradient(135deg,#0d6e4f,#1b9e77)}}
.result h3{{margin:0;font-size:1.5rem;color:#fff}} .result small{{opacity:.9}}
.stTabs [data-baseweb="tab-list"]{{gap:6px;border-bottom:2px solid #dbe6f5}}
.stTabs [data-baseweb="tab"]{{border-radius:10px 10px 0 0;padding:10px 18px;font-weight:600;color:#516079}}
.stTabs [aria-selected="true"]{{color:var(--blue);background:var(--ice)}}
div[data-testid="stMetric"]{{background:var(--ice);border:1px solid #cfe0f6;border-radius:14px;padding:10px 14px}}
button[kind="primary"]{{background:linear-gradient(135deg,var(--blue),#1e88e5);border:0;border-radius:12px;font-weight:700}}
.note{{font-size:.84rem;color:#6b7b97}}
.footer{{margin-top:48px;border-radius:20px 20px 0 0;background:var(--navy);color:#cfe0f6;padding:34px 40px 18px 40px}}
.footer .cols{{display:grid;grid-template-columns:1.6fr 1fr 1fr;gap:30px}}
.footer h5{{color:#fff;margin:0 0 10px 0;font-size:1rem}} .footer a{{color:#8ec5ff;text-decoration:none}} .footer a:hover{{text-decoration:underline}}
.footer p,.footer li{{font-size:.88rem;margin:4px 0}} .footer ul{{list-style:none;padding:0;margin:0}}
.footer .legal{{border-top:1px solid rgba(255,255,255,.15);margin-top:22px;padding-top:12px;font-size:.78rem;opacity:.85;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
@media (max-width:760px){{.hero{{padding:34px 24px 140px 24px}}.hero h1{{font-size:2.1rem}}.st-key-get_started{{padding-left:24px}}.footer .cols{{grid-template-columns:1fr}}}}
</style>
"""

def inject(st):
    st.markdown(CSS, unsafe_allow_html=True)

def topbar(subtitle=""):
    return (f'<div class="topbar"><div class="brand"><div class="logo">&#8962;</div>{C.APP_NAME}</div>'
            f'<span class="pill">{subtitle or "Class A &middot; Group 5 (Blue)"}</span></div>')

def hero(stats):
    chips = "".join(f'<div class="chip"><b>{v}</b>{l}</div>' for v, l in stats)
    return (f'<div class="hero"><span class="eyebrow">RIGA &middot; LATVIA &middot; INSIDE AIRBNB DATA &middot; {C.SNAPSHOT_LABEL.upper()}</span>'
            f'<h1>Is your Riga Airbnb priced right?</h1>'
            f'<p class="lead">Compare any listing with its neighbourhood peers, get a fair nightly price and see expected availability. '
            f'Machine-learning price benchmarking built on {stats[0][0]} Riga listings.</p><div class="chips">{chips}</div>{skyline_svg()}</div>')

def section(title, sub=""):
    return f'<div class="section-title">{title}</div><div class="section-sub">{sub}</div>'

def steps(items):
    return '<div class="cards">' + "".join(f'<div class="card"><div class="num">{i + 1}</div><h4>{t}</h4><p>{d}</p></div>' for i, (t, d) in enumerate(items)) + "</div>"

def kpis(items):
    return '<div class="kpis">' + "".join(f'<div class="kpi"><div class="v">{v}</div><div class="l">{l}</div><div class="s">{s}</div></div>' for v, l, s in items) + "</div>"

def result_banner(above, title, detail):
    return f'<div class="result {"above" if above else "below"}"><h3>{title}</h3><small>{detail}</small></div>'

def footer():
    return (f'<div class="footer"><div class="cols">'
            f'<div><h5>{C.APP_NAME}</h5><p>A web-based decision-support system that benchmarks Airbnb prices in Riga, Latvia: price segment vs. peers, fair nightly price and advertised availability.</p>'
            f'<p>ITFE3 Final Integrative Project &middot; Data Scalability and Analytics &middot; City College of San Fernando, Pampanga.</p></div>'
            f'<div><h5>Data &amp; method</h5><ul><li><a href="http://insideairbnb.com/riga/" target="_blank">Inside Airbnb &ndash; Riga</a></li>'
            f'<li>Snapshot: {C.SNAPSHOT_LABEL}</li><li>CRISP-DM &middot; DuckDB &middot; Parquet &middot; scikit-learn</li><li>Models: classification &middot; regression &middot; fair price</li></ul></div>'
            f'<div><h5>Project</h5><ul><li><a href="{C.GITHUB_URL}" target="_blank">Source code on GitHub</a></li><li>Class A &middot; Group 5 (Blue)</li>'
            f'<li>Instructor: Michael John Rivera</li><li>Photos/credits: add in assets/README</li></ul></div></div>'
            f'<div class="legal"><span>&copy; 2026 ITFE3 Class A Group 5 (Blue) &middot; Educational project</span>'
            f'<span>Not affiliated with Airbnb, Inc. Decision support only &ndash; not a guarantee of price, bookings or revenue. Aggregate data only; no host identities.</span></div></div>')
