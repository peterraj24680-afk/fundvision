"""
FundVision — Advanced Mutual Fund Intelligence Dashboard
9-Module Investor Edition · Cyberpunk Finance Aesthetic
"""

from mftool import Mftool
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ══════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════
st.set_page_config(
    page_title="FundVision — Mutual Fund Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════
# PWA Injection
# ══════════════════════════════════════════════════════
import streamlit.components.v1 as components

components.html("""
<script>

function addPWA(){

function inject(el){
document.head.appendChild(el)
}

// Manifest
if(!document.querySelector('link[rel="manifest"]')){
let m=document.createElement("link")
m.rel="manifest"
m.href="/static/manifest.json"
inject(m)
}

// Apple Icon
if(!document.querySelector('link[rel="apple-touch-icon"]')){
let a=document.createElement("link")
a.rel="apple-touch-icon"
a.href="/static/icon-192.png"
inject(a)
}

// Theme Color
if(!document.querySelector('meta[name="theme-color"]')){
let t=document.createElement("meta")
t.name="theme-color"
t.content="#060910"
inject(t)
}

// Service Worker
if('serviceWorker' in navigator){
window.addEventListener('load', function(){

navigator.serviceWorker
.register('/static/sw.js')
.then(function(reg){
console.log("FundVision SW registered:",reg.scope)
})
.catch(function(err){
console.log("SW registration failed:",err)
})

})
}

}

// Delay execution slightly so DOM exists
setTimeout(addPWA,500)

</script>
""", height=0)
# ══════════════════════════════════════════════════════
# DESIGN TOKENS
# ══════════════════════════════════════════════════════
T = {
    "bg":     "#060910",
    "s1":     "#0C1220",
    "s2":     "#101828",
    "card":   "#131F30",
    "border": "#1C2E44",
    "b2":     "#243549",
    "cyan":   "#00FFD1",
    "gold":   "#FFB800",
    "green":  "#00E676",
    "red":    "#FF4D6D",
    "violet": "#BF6EFF",
    "orange": "#FF7043",
    "text":   "#E8F4F8",
    "muted":  "#4A6580",
    "dim":    "#1E3248",
}


def _rgba(hex6: str, alpha: float) -> str:
    """Convert #RRGGBB + alpha float → rgba() for Plotly fillcolor."""
    h = hex6.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# ══════════════════════════════════════════════════════
# GLOBAL CSS  (8-digit hex is fine in CSS; only Plotly Python API rejects it)
# ══════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700;900&family=Rajdhani:wght@300;400;500;600;700&family=JetBrains+Mono:wght@300;400;500;600&display=swap');

/* ── Base ── */
html, body {{ background-color:{T['bg']}; color:{T['text']}; font-family:'Rajdhani',sans-serif; font-size:15px; }}
.stApp {{ background-color:{T['bg']}; }}
.main .block-container {{ padding:1.2rem 2.2rem 2rem; max-width:1500px; background:{T['bg']}; }}

/* ── Hide Streamlit chrome (but NOT header — sidebar toggle lives there) ── */
#MainMenu {{ visibility:hidden; }}
footer {{ visibility:hidden; }}
.stDeployButton {{ display:none !important; }}
[data-testid="stToolbar"] {{ display:none !important; }}
[data-testid="stDecoration"] {{ display:none !important; }}
[data-testid="stStatusWidget"] {{ display:none !important; }}

/* ── Keep header visible but transparent so sidebar button works ── */
header[data-testid="stHeader"] {{
  background:transparent !important;
  border-bottom:none !important;
}}

/* ── Sidebar container ── */
section[data-testid="stSidebar"] {{
  background:{T['s1']} !important;
  border-right:1px solid {T['border']} !important;
  min-width:260px;
}}
section[data-testid="stSidebar"] > div {{
  background:{T['s1']} !important;
  padding-top:1rem;
}}

/* ── Sidebar text — target specific elements, NOT wildcard * ── */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div {{
  color:{T['text']} !important;
}}
section[data-testid="stSidebar"] .stMarkdown {{
  color:{T['text']} !important;
}}

/* ── Sidebar selectbox / inputs ── */
section[data-testid="stSidebar"] [data-baseweb="select"] {{
  background:{T['s2']} !important;
  border-color:{T['border']} !important;
}}
section[data-testid="stSidebar"] [data-baseweb="select"] * {{
  background:{T['s2']} !important;
  color:{T['text']} !important;
}}
section[data-testid="stSidebar"] input {{
  background:{T['s2']} !important;
  border-color:{T['border']} !important;
  color:{T['text']} !important;
}}

/* ── Sidebar LOAD button ── */
section[data-testid="stSidebar"] .stButton button {{
  background:{T['card']} !important;
  border:1px solid {T['border']} !important;
  color:{T['cyan']} !important;
  font-family:'JetBrains Mono',monospace !important;
  font-size:0.72rem !important;
  letter-spacing:0.5px;
  transition:all 0.2s;
  width:100%;
}}
section[data-testid="stSidebar"] .stButton button:hover {{
  border-color:{T['cyan']} !important;
  box-shadow:0 0 12px {T['cyan']}44 !important;
}}

/* ── Sidebar collapse/expand arrow — keep it visible ── */
[data-testid="stSidebarCollapseButton"] {{
  background:{T['card']} !important;
  border:1px solid {T['border']} !important;
  border-radius:6px !important;
}}
[data-testid="stSidebarCollapseButton"] svg {{
  fill:{T['cyan']} !important;
  color:{T['cyan']} !important;
}}
[data-testid="stSidebarCollapseButton"]:hover {{
  border-color:{T['cyan']} !important;
  box-shadow:0 0 10px {T['cyan']}44 !important;
}}

/* ── Main area sidebar toggle button (the > arrow on left edge) ── */
[data-testid="stSidebarToggle"] {{
  background:{T['card']} !important;
  border:1px solid {T['border']} !important;
  border-radius:0 6px 6px 0 !important;
}}
[data-testid="stSidebarToggle"] svg {{
  fill:{T['cyan']} !important;
}}
[data-testid="stSidebarToggle"]:hover {{
  background:{T['s2']} !important;
  border-color:{T['cyan']} !important;
}}

/* Header */
.fv-header {{
  display:flex; align-items:center; justify-content:space-between;
  padding:1.2rem 0 1rem;
  border-bottom:1px solid {T['border']};
  margin-bottom:1.6rem;
  position:relative;
}}
.fv-header::after {{
  content:''; position:absolute; bottom:-1px; left:0;
  width:220px; height:1px;
  background:linear-gradient(90deg,{T['cyan']},{T['violet']}00);
}}
.fv-logo {{
  font-family:'Orbitron',monospace; font-size:1.75rem; font-weight:900;
  letter-spacing:2px; color:{T['text']};
  text-shadow:0 0 30px {T['cyan']}44;
}}
.fv-logo em {{ color:{T['cyan']}; font-style:normal; text-shadow:0 0 20px {T['cyan']}88; }}
.fv-sub {{
  font-family:'JetBrains Mono',monospace; font-size:0.62rem;
  letter-spacing:3px; color:{T['muted']}; text-transform:uppercase; margin-top:3px;
}}
.fv-badge {{
  display:inline-flex; align-items:center; gap:7px;
  padding:6px 14px; border-radius:4px;
  background:{T['green']}12; border:1px solid {T['green']}40;
  color:{T['green']}; font-family:'JetBrains Mono',monospace;
  font-size:0.65rem; letter-spacing:2px;
}}
.fv-dot {{
  width:6px; height:6px; border-radius:50%; background:{T['green']};
  animation:blink 1.4s ease-in-out infinite;
}}
@keyframes blink {{0%,100%{{opacity:1;box-shadow:0 0 6px {T['green']};}}50%{{opacity:0.2;box-shadow:none;}}}}

/* Section title */
.st-title {{
  font-family:'Orbitron',monospace; font-size:0.95rem; font-weight:700;
  letter-spacing:2px; color:{T['cyan']}; text-transform:uppercase;
  margin:1.6rem 0 0.9rem; display:flex; align-items:center; gap:12px;
}}
.st-title::after {{ content:''; flex:1; height:1px; background:linear-gradient(90deg,{T['border']},transparent); }}

/* KPI Grid */
.kpi-grid {{
  display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin-bottom:1.5rem;
}}
.kpi-card {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:8px;
  padding:1.1rem 1.3rem; position:relative; overflow:hidden;
  transition:border-color 0.2s,transform 0.15s;
}}
.kpi-card:hover{{ border-color:{T['cyan']}55; transform:translateY(-1px); }}
.kpi-card .top-bar {{ position:absolute; top:0; left:0; right:0; height:2px; }}
.kpi-label {{
  font-family:'JetBrains Mono',monospace; font-size:0.62rem;
  letter-spacing:2px; text-transform:uppercase; color:{T['muted']}; margin-bottom:0.45rem;
}}
.kpi-val {{
  font-family:'Orbitron',monospace; font-size:1.55rem; font-weight:700;
  color:{T['text']}; line-height:1.1;
}}
.kpi-sub {{ font-family:'JetBrains Mono',monospace; font-size:0.68rem; color:{T['green']}; margin-top:0.3rem; }}
.kpi-sub.neg {{ color:{T['red']}; }}

/* Info / Warn boxes */
.ib {{
  background:{T['cyan']}0C; border:1px solid {T['cyan']}28; border-radius:6px;
  padding:0.8rem 1.1rem; color:{T['cyan']}; font-family:'JetBrains Mono',monospace;
  font-size:0.75rem; margin:0.5rem 0;
}}
.wb {{
  background:{T['gold']}0C; border:1px solid {T['gold']}30; border-radius:6px;
  padding:0.8rem 1.1rem; color:{T['gold']}; font-family:'JetBrains Mono',monospace;
  font-size:0.75rem; margin:0.5rem 0;
}}

/* Grade card */
.grade-wrap {{
  display:flex; align-items:center; justify-content:center; flex-direction:column;
  padding:1.5rem; background:{T['card']}; border:1px solid {T['border']};
  border-radius:12px; text-align:center; position:relative; overflow:hidden;
}}
.grade-letter {{ font-family:'Orbitron',monospace; font-size:5rem; font-weight:900; line-height:1; }}
.grade-name {{ font-family:'JetBrains Mono',monospace; font-size:0.7rem; letter-spacing:2px; text-transform:uppercase; margin-top:0.4rem; color:{T['muted']}; }}

/* Fund / Rank rows */
.fund-row {{
  display:flex; align-items:center; justify-content:space-between;
  background:{T['card']}; border:1px solid {T['border']}; border-radius:6px;
  padding:0.7rem 1rem; margin-bottom:0.5rem;
  font-family:'JetBrains Mono',monospace; font-size:0.78rem;
}}
.fund-row:hover {{ border-color:{T['cyan']}44; }}
.rank-row {{
  display:flex; align-items:center; gap:1rem; padding:0.65rem 1rem;
  background:{T['card']}; border:1px solid {T['border']}; border-radius:6px;
  margin-bottom:0.4rem; font-family:'JetBrains Mono',monospace; font-size:0.75rem;
  transition:border-color 0.15s;
}}
.rank-row:hover {{ border-color:{T['violet']}55; }}
.rank-num {{ font-family:'Orbitron',monospace; font-size:1.1rem; font-weight:700; min-width:36px; text-align:center; }}

/* Watchlist card */
.watch-card {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:10px;
  padding:1rem 1.2rem; margin-bottom:0.7rem;
  transition:border-color 0.2s, box-shadow 0.2s;
}}
.watch-card:hover {{ border-color:{T['cyan']}55; box-shadow:0 0 20px {T['cyan']}0A; }}

/* Metric container */
[data-testid="metric-container"] {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:8px;
  padding:0.9rem 1rem !important;
}}
[data-testid="metric-container"] label {{
  color:{T['muted']} !important; font-family:'JetBrains Mono',monospace !important;
  font-size:0.62rem !important; letter-spacing:1.5px; text-transform:uppercase;
}}
[data-testid="metric-container"] [data-testid="stMetricValue"] {{
  font-family:'Orbitron',monospace !important; font-size:1.35rem !important; color:{T['text']} !important;
}}

/* Dataframe */
.dataframe thead tr th {{
  background:{T['s2']} !important; color:{T['cyan']} !important;
  font-family:'JetBrains Mono',monospace; font-size:0.68rem;
  letter-spacing:1px; border-bottom:1px solid {T['border']} !important;
}}
.dataframe tbody tr td {{
  background:{T['card']} !important; color:{T['text']} !important;
  font-family:'JetBrains Mono',monospace; font-size:0.78rem;
  border-bottom:1px solid {T['dim']} !important;
}}
.dataframe tbody tr:hover td {{ background:{T['s2']} !important; }}

/* ── Header section title ── */
.fv-header {{
  display:flex; align-items:center; justify-content:space-between;
  padding:1.2rem 0 1rem;
  border-bottom:1px solid {T['border']};
  margin-bottom:1.6rem;
  position:relative;
}}
.fv-header::after {{
  content:''; position:absolute; bottom:-1px; left:0;
  width:220px; height:1px;
  background:linear-gradient(90deg,{T['cyan']},{T['violet']}00);
}}
.fv-logo {{
  font-family:'Orbitron',monospace; font-size:1.75rem; font-weight:900;
  letter-spacing:2px; color:{T['text']};
  text-shadow:0 0 30px {T['cyan']}44;
}}
.fv-logo em {{ color:{T['cyan']}; font-style:normal; text-shadow:0 0 20px {T['cyan']}88; }}
.fv-sub {{
  font-family:'JetBrains Mono',monospace; font-size:0.62rem;
  letter-spacing:3px; color:{T['muted']}; text-transform:uppercase; margin-top:3px;
}}
.fv-badge {{
  display:inline-flex; align-items:center; gap:7px;
  padding:6px 14px; border-radius:4px;
  background:{T['green']}12; border:1px solid {T['green']}40;
  color:{T['green']}; font-family:'JetBrains Mono',monospace;
  font-size:0.65rem; letter-spacing:2px;
}}
.fv-dot {{
  width:6px; height:6px; border-radius:50%; background:{T['green']};
  animation:blink 1.4s ease-in-out infinite;
}}
@keyframes blink {{0%,100%{{opacity:1;box-shadow:0 0 6px {T['green']};}}50%{{opacity:0.2;box-shadow:none;}}}}

/* ── Section title ── */
.st-title {{
  font-family:'Orbitron',monospace; font-size:0.95rem; font-weight:700;
  letter-spacing:2px; color:{T['cyan']}; text-transform:uppercase;
  margin:1.6rem 0 0.9rem; display:flex; align-items:center; gap:12px;
}}
.st-title::after {{ content:''; flex:1; height:1px; background:linear-gradient(90deg,{T['border']},transparent); }}

/* ── KPI Grid ── */
.kpi-grid {{
  display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin-bottom:1.5rem;
}}
.kpi-card {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:8px;
  padding:1.1rem 1.3rem; position:relative; overflow:hidden;
  transition:border-color 0.2s,transform 0.15s;
}}
.kpi-card:hover {{ border-color:{T['cyan']}55; transform:translateY(-1px); }}
.kpi-card .top-bar {{ position:absolute; top:0; left:0; right:0; height:2px; }}
.kpi-label {{
  font-family:'JetBrains Mono',monospace; font-size:0.62rem;
  letter-spacing:2px; text-transform:uppercase; color:{T['muted']}; margin-bottom:0.45rem;
}}
.kpi-val {{
  font-family:'Orbitron',monospace; font-size:1.55rem; font-weight:700;
  color:{T['text']}; line-height:1.1;
}}
.kpi-sub {{ font-family:'JetBrains Mono',monospace; font-size:0.68rem; color:{T['green']}; margin-top:0.3rem; }}
.kpi-sub.neg {{ color:{T['red']}; }}

/* ── Info / Warn boxes ── */
.ib {{
  background:{T['cyan']}0C; border:1px solid {T['cyan']}28; border-radius:6px;
  padding:0.8rem 1.1rem; color:{T['cyan']}; font-family:'JetBrains Mono',monospace;
  font-size:0.75rem; margin:0.5rem 0;
}}
.wb {{
  background:{T['gold']}0C; border:1px solid {T['gold']}30; border-radius:6px;
  padding:0.8rem 1.1rem; color:{T['gold']}; font-family:'JetBrains Mono',monospace;
  font-size:0.75rem; margin:0.5rem 0;
}}

/* ── Grade card ── */
.grade-wrap {{
  display:flex; align-items:center; justify-content:center; flex-direction:column;
  padding:1.5rem; background:{T['card']}; border:1px solid {T['border']};
  border-radius:12px; text-align:center; position:relative; overflow:hidden;
}}
.grade-letter {{ font-family:'Orbitron',monospace; font-size:5rem; font-weight:900; line-height:1; }}
.grade-name {{ font-family:'JetBrains Mono',monospace; font-size:0.7rem; letter-spacing:2px; text-transform:uppercase; margin-top:0.4rem; color:{T['muted']}; }}

/* ── Fund / Rank rows ── */
.fund-row {{
  display:flex; align-items:center; justify-content:space-between;
  background:{T['card']}; border:1px solid {T['border']}; border-radius:6px;
  padding:0.7rem 1rem; margin-bottom:0.5rem;
  font-family:'JetBrains Mono',monospace; font-size:0.78rem;
}}
.fund-row:hover {{ border-color:{T['cyan']}44; }}
.rank-row {{
  display:flex; align-items:center; gap:1rem; padding:0.65rem 1rem;
  background:{T['card']}; border:1px solid {T['border']}; border-radius:6px;
  margin-bottom:0.4rem; font-family:'JetBrains Mono',monospace; font-size:0.75rem;
  transition:border-color 0.15s;
}}
.rank-row:hover {{ border-color:{T['violet']}55; }}
.rank-num {{ font-family:'Orbitron',monospace; font-size:1.1rem; font-weight:700; min-width:36px; text-align:center; }}

/* ── Watchlist card ── */
.watch-card {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:10px;
  padding:1rem 1.2rem; margin-bottom:0.7rem;
  transition:border-color 0.2s, box-shadow 0.2s;
}}
.watch-card:hover {{ border-color:{T['cyan']}55; box-shadow:0 0 20px {T['cyan']}0A; }}

/* ── Metric container ── */
[data-testid="metric-container"] {{
  background:{T['card']}; border:1px solid {T['border']}; border-radius:8px;
  padding:0.9rem 1rem !important;
}}
[data-testid="metric-container"] label {{
  color:{T['muted']} !important; font-family:'JetBrains Mono',monospace !important;
  font-size:0.62rem !important; letter-spacing:1.5px; text-transform:uppercase;
}}
[data-testid="metric-container"] [data-testid="stMetricValue"] {{
  font-family:'Orbitron',monospace !important; font-size:1.35rem !important; color:{T['text']} !important;
}}

/* ── Dataframe ── */
.dataframe thead tr th {{
  background:{T['s2']} !important; color:{T['cyan']} !important;
  font-family:'JetBrains Mono',monospace; font-size:0.68rem;
  letter-spacing:1px; border-bottom:1px solid {T['border']} !important;
}}
.dataframe tbody tr td {{
  background:{T['card']} !important; color:{T['text']} !important;
  font-family:'JetBrains Mono',monospace; font-size:0.78rem;
  border-bottom:1px solid {T['dim']} !important;
}}
.dataframe tbody tr:hover td {{ background:{T['s2']} !important; }}

/* ── Widgets (main area only — sidebar handled above) ── */
.main .stRadio label, .main .stSelectbox label,
.main .stSlider label, .main .stMultiSelect label,
.main .stNumberInput label, .main .stTextInput label {{
  font-family:'JetBrains Mono',monospace !important; font-size:0.7rem !important;
  letter-spacing:1px !important; text-transform:uppercase; color:{T['muted']} !important;
}}
.main div[data-baseweb="select"] {{ background:{T['s2']} !important; border-color:{T['border']} !important; }}
.main div[data-baseweb="select"] * {{ color:{T['text']} !important; }}
.main [data-baseweb="menu"] {{ background:{T['s2']} !important; border-color:{T['border']} !important; }}
.main [data-baseweb="menu"] li {{ color:{T['text']} !important; }}
.main [data-baseweb="menu"] li:hover {{ background:{T['card']} !important; }}
.stMultiSelect [data-baseweb="tag"] {{
  background:{T['cyan']}22 !important; border:1px solid {T['cyan']}44 !important;
}}
.stProgress > div > div {{ background:linear-gradient(90deg,{T['cyan']},{T['violet']}) !important; }}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{ background:{T['s2']}; border-radius:8px; padding:4px; gap:4px; }}
.stTabs [data-baseweb="tab"] {{
  background:transparent; color:{T['muted']} !important;
  font-family:'JetBrains Mono',monospace; font-size:0.72rem; letter-spacing:1px;
  border-radius:6px; padding:6px 14px; transition:all 0.15s;
}}
.stTabs [aria-selected="true"] {{
  background:{T['card']} !important; color:{T['cyan']} !important;
  border-bottom:2px solid {T['cyan']} !important;
}}

/* ── Expander ── */
.streamlit-expanderHeader {{
  background:{T['card']} !important; border:1px solid {T['border']} !important;
  border-radius:8px !important; color:{T['text']} !important;
  font-family:'JetBrains Mono',monospace !important; font-size:0.75rem !important;
}}
.streamlit-expanderContent {{
  background:{T['s2']} !important; border:1px solid {T['border']} !important;
  border-top:none !important;
}}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width:4px; height:4px; }}
::-webkit-scrollbar-track {{ background:{T['bg']}; }}
::-webkit-scrollbar-thumb {{ background:{T['border']}; border-radius:4px; }}
::-webkit-scrollbar-thumb:hover {{ background:{T['cyan']}88; }}

/* ── Noise grain overlay ── */
.noise {{
  position:fixed; top:0; left:0; width:100%; height:100%;
  pointer-events:none; z-index:9999; opacity:0.022;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}}
</style>
<div class="noise"></div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# PLOTLY BASE THEME
# ══════════════════════════════════════════════════════
PL = dict(
    paper_bgcolor=T["s1"],
    plot_bgcolor=T["bg"],
    font=dict(family="JetBrains Mono, monospace", color="#4A6580", size=11),
    xaxis=dict(gridcolor=T["dim"], linecolor=T["border"], tickcolor=T["border"], zeroline=False),
    yaxis=dict(gridcolor=T["dim"], linecolor=T["border"], tickcolor=T["border"], zeroline=False),
    margin=dict(l=55, r=25, t=55, b=45),
    legend=dict(bgcolor=T["s2"], bordercolor=T["border"], borderwidth=1,
                font=dict(family="JetBrains Mono", size=10)),
    colorway=[T["cyan"], T["gold"], T["green"], T["red"], T["violet"], T["orange"]],
)


def atheme(fig, title="", h=420):
    fig.update_layout(
        **PL, height=h,
        title=dict(text=title, font=dict(family="Orbitron, monospace", size=13, color=T["text"]),
                   x=0, xref="paper")
    )
    return fig


# ══════════════════════════════════════════════════════
# BACKEND
# ══════════════════════════════════════════════════════
@st.cache_resource
def _mf():
    return Mftool()

mf = _mf()


@st.cache_data(ttl=86400)
def load_schemes():
    try:
        codes = mf.get_scheme_codes()
        return {v: k for k, v in codes.items()}
    except Exception:
        return {}


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_nav(code: str) -> pd.DataFrame:
    try:
        raw = mf.get_scheme_historical_nav(code, as_Dataframe=True)
        if raw is None or raw.empty:
            return pd.DataFrame()
        df = raw.reset_index().rename(columns={"index": "date"})
        df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
        df["nav"]  = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)
        return df
    except Exception:
        return pd.DataFrame()


def nav_metrics(nav: pd.DataFrame) -> dict:
    if nav.empty or len(nav) < 2:
        return {}
    s = nav.sort_values("date")
    cur  = float(s["nav"].iloc[-1])
    prev = float(s["nav"].iloc[-2])
    chg1d = (cur - prev) / prev * 100 if prev else 0.0

    def ret(days):
        cut = s["date"].max() - pd.Timedelta(days=days)
        sub = s[s["date"] >= cut]
        if len(sub) < 2:
            return None
        return (float(sub["nav"].iloc[-1]) / float(sub["nav"].iloc[0]) - 1) * 100

    r       = s["nav"].pct_change().dropna()
    vol     = float(r.std() * np.sqrt(252) * 100)
    ann_r   = float(((1 + r.mean()) ** 252 - 1) * 100)
    sharpe  = float((ann_r / 100 - 0.06) / (vol / 100)) if vol else float("nan")
    sortd   = float(r[r < 0].std() * np.sqrt(252) * 100)
    sortino = float((ann_r / 100 - 0.06) / (sortd / 100)) if sortd else float("nan")
    dd      = (s["nav"] / s["nav"].cummax() - 1) * 100
    max_dd  = float(dd.min())
    var95   = float(r.quantile(0.05) * 100)

    s2 = s.copy()
    s2["ym"] = s2["date"].dt.to_period("M")
    monthly  = s2.groupby("ym")["nav"].last().pct_change().dropna()
    consist  = float((monthly > 0).mean() * 100) if len(monthly) else 50.0

    return dict(
        cur=cur, chg1d=chg1d,
        ret1m=ret(30), ret3m=ret(90), ret6m=ret(182), ret1y=ret(365), ret3y=ret(1095),
        vol=vol, ann_r=ann_r, sharpe=sharpe, sortino=sortino,
        max_dd=max_dd, var95=var95, consistency=consist,
        mean_daily=float(r.mean()), std_daily=float(r.std()),
    )


def grade_fund(m: dict) -> tuple:
    if not m:
        return ("?", T["muted"], "NO DATA")
    score = 0
    sh  = m.get("sharpe", 0) or 0
    r1y = m.get("ret1y") or 0
    mdd = m.get("max_dd", -50) or -50
    con = m.get("consistency", 50) or 50
    vol = m.get("vol", 20) or 20
    score += min(sh * 15, 30)
    score += min(max(r1y / 2, 0), 25)
    score += max(20 + mdd * 0.3, 0)
    score += con * 0.15
    score += max(10 - vol * 0.2, 0)
    if   score >= 70: return ("A+", T["cyan"],   "EXCEPTIONAL")
    elif score >= 58: return ("A",  T["green"],  "EXCELLENT")
    elif score >= 46: return ("B+", T["gold"],   "ABOVE AVERAGE")
    elif score >= 36: return ("B",  T["gold"],   "AVERAGE")
    elif score >= 26: return ("C",  T["orange"], "BELOW AVERAGE")
    else:             return ("D",  T["red"],    "POOR")


# ══════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════
st.markdown(f"""
<div class="fv-header">
  <div>
    <div class="fv-logo">FUND<em>VISION</em></div>
    <div class="fv-sub">Mutual Fund Intelligence · AMFI Live Data</div>
  </div>
  <div style="display:flex;flex-direction:column;align-items:flex-end;gap:8px;">
    <div class="fv-badge"><div class="fv-dot"></div>LIVE FEED</div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;
                color:{T['muted']};letter-spacing:1px;">NOT INVESTMENT ADVICE</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="font-family:'Orbitron',monospace;font-size:0.85rem;font-weight:700;
                color:{T['cyan']};letter-spacing:2px;margin-bottom:0.3rem;">MODULES</div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;
                color:{T['muted']};letter-spacing:1.5px;margin-bottom:1rem;">SELECT MODULE</div>
    """, unsafe_allow_html=True)

    MODULES = [
        "📄  Scheme Details",
        "🏆  Fund Score Card",
        "🧠  Fund X-Ray",
        "🔀  Portfolio Builder",
        "🎯  Category Ranker",
        "─────────────────────",
        "📊  Market Pulse",
        "💡  Smart Screener",
        "⚡  NAV Watchlist",
        "🎲  Monte Carlo Sim",
    ]
    option = st.selectbox("nav", MODULES, label_visibility="collapsed")

    st.markdown("<hr style='border-color:#1C2E44;margin:1rem 0'>", unsafe_allow_html=True)
    if st.button("⚡ LOAD / REFRESH SCHEMES", use_container_width=True):
        load_schemes.clear()
        fetch_nav.clear()
        st.rerun()

    scheme_names = load_schemes()
    if scheme_names:
        st.markdown(f"""
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.65rem;
                    color:{T['green']};margin-top:0.4rem;letter-spacing:1px;">
          ✓ {len(scheme_names):,} SCHEMES LOADED</div>""", unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="wb" style="margin-top:0.4rem;">Press ⚡ to load schemes</div>',
                    unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#1C2E44;margin:1rem 0'>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;
                color:{T['muted']};line-height:1.8;text-align:center;">
      DATA · AMFI INDIA · MFTOOL<br>
      <span style="color:{T['gold']}">⚠ EDUCATIONAL USE ONLY</span>
    </div>""", unsafe_allow_html=True)

# ── Separator guard ──
if "─" in option:
    st.markdown('<div class="ib">Select a module from the sidebar.</div>', unsafe_allow_html=True)
    st.stop()


def need_schemes():
    if not scheme_names:
        st.markdown('<div class="ib">⚡ Press <b>LOAD / REFRESH SCHEMES</b> in the sidebar first.</div>',
                    unsafe_allow_html=True)
        st.stop()


# ══════════════════════════════════════════════════════
# MODULE 1 · SCHEME DETAILS
# ══════════════════════════════════════════════════════
if "Scheme Details" in option:
    st.markdown('<div class="st-title">📄 Scheme Details</div>', unsafe_allow_html=True)
    need_schemes()

    search_kw = st.text_input("🔍 Search fund name", "", placeholder="e.g. Bluechip, Axis, HDFC…")
    filtered_names = sorted([n for n in scheme_names if search_kw.lower() in n.lower()]) \
        if search_kw else sorted(scheme_names.keys())

    if not filtered_names:
        st.markdown('<div class="wb">No funds matched your search.</div>', unsafe_allow_html=True)
    else:
        sel  = st.selectbox("Select Scheme", filtered_names)
        code = scheme_names[sel]

        col_det, col_nav = st.columns([1, 1])
        with col_det:
            st.markdown('<div class="st-title">📋 Fund Information</div>', unsafe_allow_html=True)
            try:
                details = mf.get_scheme_details(code)
                if details:
                    items = details.items() if isinstance(details, dict) \
                        else pd.DataFrame(details).iloc[0].items()
                    for k, v in items:
                        val_color = T["cyan"] if str(k).lower() in ("scheme_name","fund_house") else T["text"]
                        st.markdown(f"""
                        <div style="display:flex;border-bottom:1px solid {T['dim']};
                                    padding:0.55rem 0;gap:1rem;align-items:flex-start;">
                          <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;
                                      color:{T['muted']};min-width:180px;text-transform:uppercase;
                                      letter-spacing:0.5px;padding-top:2px;">{k}</div>
                          <div style="font-family:'Rajdhani',sans-serif;font-size:0.92rem;
                                      color:{val_color};font-weight:500;">{v}</div>
                        </div>""", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Failed to load details: {e}")

        with col_nav:
            st.markdown('<div class="st-title">📈 NAV Snapshot</div>', unsafe_allow_html=True)
            with st.spinner("Loading NAV…"):
                nav = fetch_nav(code)
            if nav.empty:
                st.markdown('<div class="wb">No NAV data available.</div>', unsafe_allow_html=True)
            else:
                m = nav_metrics(nav)
                if m:
                    ret1y_v = m.get("ret1y") or 0
                    ret_c   = T["green"] if ret1y_v >= 0 else T["red"]
                    st.markdown(f"""
                    <div class="kpi-grid" style="grid-template-columns:repeat(2,1fr);margin-bottom:1rem;">
                      <div class="kpi-card">
                        <div class="top-bar" style="background:{T['cyan']}"></div>
                        <div class="kpi-label">Latest NAV</div>
                        <div class="kpi-val">₹{m['cur']:.4f}</div>
                        <div class="kpi-sub {'kpi-sub neg' if m['chg1d']<0 else 'kpi-sub'}">
                          {'▲' if m['chg1d']>=0 else '▼'} {abs(m['chg1d']):.3f}% 1D
                        </div>
                      </div>
                      <div class="kpi-card">
                        <div class="top-bar" style="background:{ret_c}"></div>
                        <div class="kpi-label">1Y Return</div>
                        <div class="kpi-val" style="color:{ret_c};">{ret1y_v:+.2f}%</div>
                        <div class="kpi-sub">Sharpe: {m['sharpe']:.2f}</div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                # Mini NAV chart — last 1 year
                cutoff = nav["date"].max() - pd.Timedelta(days=365)
                recent = nav[nav["date"] >= cutoff]
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=recent["date"], y=recent["nav"],
                    fill="tozeroy",
                    fillcolor=_rgba(T["cyan"], 0.05),
                    line=dict(color=T["cyan"], width=2),
                    name="NAV"
                ))
                atheme(fig, "1-Year NAV Trend", h=320)
                st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════
# MODULE 2 · FUND SCORE CARD
# ══════════════════════════════════════════════════════
elif "Score Card" in option:
    st.markdown('<div class="st-title">🏆 Fund Score Card</div>', unsafe_allow_html=True)
    st.markdown('<div class="ib">Composite grading: Returns · Risk · Consistency · Efficiency — A+ to D</div>',
                unsafe_allow_html=True)
    need_schemes()

    sel  = st.selectbox("Select Fund to Grade", sorted(scheme_names.keys()))
    code = scheme_names[sel]

    with st.spinner("Computing score card…"):
        nav = fetch_nav(code)

    if nav.empty:
        st.markdown('<div class="wb">No NAV data.</div>', unsafe_allow_html=True)
    else:
        m = nav_metrics(nav)
        if not m:
            st.markdown('<div class="wb">Insufficient data.</div>', unsafe_allow_html=True)
        else:
            grade, gcolor, glabel = grade_fund(m)

            def clamp(v, lo, hi):
                return max(lo, min(hi, float(v)))

            sharpe_s  = clamp((m["sharpe"] + 1) / 3 * 100, 0, 100)
            ret1y_s   = clamp(((m["ret1y"] or 0) + 20) / 60 * 100, 0, 100)
            vol_s     = clamp((30 - m["vol"]) / 25 * 100, 0, 100)
            mdd_s     = clamp((40 + m["max_dd"]) / 40 * 100, 0, 100)
            consist_s = clamp(m["consistency"], 0, 100)
            sortino_s = clamp((m["sortino"] + 1) / 3 * 100, 0, 100)

            dims   = ["Returns", "Sharpe", "Consistency", "Low Volatility", "Low Drawdown", "Sortino"]
            scores = [ret1y_s, sharpe_s, consist_s, vol_s, mdd_s, sortino_s]

            col_g, col_r, col_b = st.columns([1, 2, 2])

            with col_g:
                st.markdown(f"""
                <div class="grade-wrap" style="border-color:{gcolor}44;height:290px;
                             box-shadow:0 0 40px {gcolor}15;">
                  <div class="grade-letter" style="color:{gcolor};
                       text-shadow:0 0 40px {gcolor}88;">{grade}</div>
                  <div class="grade-name">{glabel}</div>
                  <div style="margin-top:1.2rem;font-family:'JetBrains Mono',monospace;
                              font-size:0.65rem;color:{T['muted']};line-height:2;">
                    ANN. RETURN &nbsp;<span style="color:{T['text']}">{m['ann_r']:+.2f}%</span><br>
                    SHARPE &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:{T['text']}">{m['sharpe']:.2f}</span><br>
                    MAX DD &nbsp;&nbsp;&nbsp;&nbsp;<span style="color:{T['red']}">{m['max_dd']:.2f}%</span><br>
                    CONSISTENCY&nbsp;<span style="color:{T['text']}">{m['consistency']:.1f}%</span>
                  </div>
                </div>""", unsafe_allow_html=True)

            with col_r:
                cats = dims + [dims[0]]
                vals = scores + [scores[0]]
                fig_r = go.Figure()
                fig_r.add_trace(go.Scatterpolar(
                    r=vals, theta=cats, fill="toself",
                    fillcolor=_rgba(gcolor, 0.09),
                    line=dict(color=gcolor, width=2),
                    name="Score"
                ))
                fig_r.update_layout(
                    polar=dict(
                        bgcolor=T["bg"],
                        radialaxis=dict(visible=True, range=[0, 100],
                                        gridcolor=T["dim"], linecolor=T["dim"],
                                        tickfont=dict(family="JetBrains Mono", size=8, color=T["muted"])),
                        angularaxis=dict(gridcolor=T["dim"],
                                         tickfont=dict(family="JetBrains Mono", size=9, color=T["text"]))
                    ),
                    paper_bgcolor=T["s1"], plot_bgcolor=T["bg"],
                    showlegend=False, height=300,
                    margin=dict(l=50, r=50, t=30, b=30),
                    title=dict(text="Radar Score",
                               font=dict(family="Orbitron", size=12, color=T["text"]))
                )
                st.plotly_chart(fig_r, use_container_width=True)

            with col_b:
                bar_c = [T["green"] if s >= 60 else T["gold"] if s >= 40 else T["red"]
                         for s in scores]
                fig_b = go.Figure()
                fig_b.add_trace(go.Bar(
                    x=scores, y=dims, orientation="h",
                    marker=dict(color=bar_c, line=dict(color=T["border"], width=0.5)),
                    text=[f"{s:.0f}" for s in scores],
                    textposition="inside",
                    textfont=dict(family="JetBrains Mono", size=10, color=T["bg"])
                ))
                atheme(fig_b, "Dimension Scores (/100)", h=300)
                fig_b.update_layout(xaxis=dict(range=[0, 100], gridcolor=T["dim"]))
                st.plotly_chart(fig_b, use_container_width=True)

            # Period returns strip
            st.markdown('<div class="st-title">📅 Period Returns</div>', unsafe_allow_html=True)
            p_map = {"1M": m["ret1m"], "3M": m["ret3m"], "6M": m["ret6m"],
                     "1Y": m["ret1y"], "3Y": m["ret3y"]}
            cols5 = st.columns(5)
            for (lbl, val), col in zip(p_map.items(), cols5):
                with col:
                    c = T["green"] if (val or 0) >= 0 else T["red"]
                    st.markdown(f"""
                    <div class="kpi-card" style="text-align:center;">
                      <div class="top-bar" style="background:{c}"></div>
                      <div class="kpi-label">{lbl}</div>
                      <div class="kpi-val" style="font-size:1.2rem;color:{c};">
                        {f"{val:+.2f}%" if val is not None else "—"}
                      </div>
                    </div>""", unsafe_allow_html=True)

            # Gauge-style overall score display
            st.markdown('<div class="st-title">🎯 Composite Score Gauge</div>', unsafe_allow_html=True)
            composite = float(np.mean(scores))
            fig_g = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=composite,
                delta={"reference": 50, "valueformat": ".1f",
                       "font": {"family": "JetBrains Mono", "size": 14}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": T["muted"],
                              "tickfont": {"family": "JetBrains Mono", "size": 10}},
                    "bar": {"color": gcolor, "thickness": 0.25},
                    "bgcolor": T["card"],
                    "bordercolor": T["border"],
                    "steps": [
                        {"range": [0, 30],  "color": _rgba(T["red"],    0.15)},
                        {"range": [30, 55], "color": _rgba(T["gold"],   0.15)},
                        {"range": [55, 75], "color": _rgba(T["green"],  0.12)},
                        {"range": [75, 100],"color": _rgba(T["cyan"],   0.12)},
                    ],
                    "threshold": {"line": {"color": gcolor, "width": 3}, "value": composite}
                },
                number={"font": {"family": "Orbitron", "size": 36, "color": gcolor},
                        "suffix": "/100"}
            ))
            fig_g.update_layout(
                paper_bgcolor=T["s1"], height=280,
                font=dict(family="JetBrains Mono", color=T["muted"]),
                margin=dict(l=30, r=30, t=30, b=10)
            )
            st.plotly_chart(fig_g, use_container_width=True)


# ══════════════════════════════════════════════════════
# MODULE 3 · FUND X-RAY
# ══════════════════════════════════════════════════════
elif "X-Ray" in option:
    st.markdown('<div class="st-title">🧠 Fund X-Ray — Deep Dive Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="ib">Rolling metrics · Drawdown recovery · Calendar heatmap · Streak analysis</div>',
                unsafe_allow_html=True)
    need_schemes()

    sel  = st.selectbox("Select Fund", sorted(scheme_names.keys()))
    code = scheme_names[sel]

    with st.spinner("Deep analysis running…"):
        nav = fetch_nav(code)

    if nav.empty or len(nav) < 100:
        st.markdown('<div class="wb">Need 100+ data points for X-Ray.</div>', unsafe_allow_html=True)
    else:
        nav = nav.copy()
        nav["rets"] = nav["nav"].pct_change()
        nav["cum"]  = (1 + nav["nav"].pct_change()).cumprod() - 1
        nav["dd"]   = nav["nav"] / nav["nav"].cummax() - 1
        nav.dropna(subset=["rets"], inplace=True)

        m = nav_metrics(nav)
        grade, gcolor, _ = grade_fund(m)

        st.markdown(f"""
        <div class="kpi-grid" style="grid-template-columns:repeat(5,1fr);">
          <div class="kpi-card">
            <div class="top-bar" style="background:{gcolor}"></div>
            <div class="kpi-label">Fund Grade</div>
            <div class="kpi-val" style="color:{gcolor};font-size:2.2rem;">{grade}</div>
          </div>
          <div class="kpi-card">
            <div class="top-bar" style="background:{T['cyan']}"></div>
            <div class="kpi-label">Ann. Return</div>
            <div class="kpi-val">{m['ann_r']:+.2f}%</div>
            <div class="kpi-sub">1Y: {f"{m['ret1y']:+.2f}%" if m['ret1y'] else "—"}</div>
          </div>
          <div class="kpi-card">
            <div class="top-bar" style="background:{T['gold']}"></div>
            <div class="kpi-label">Sharpe / Sortino</div>
            <div class="kpi-val">{m['sharpe']:.2f} / {m['sortino']:.2f}</div>
          </div>
          <div class="kpi-card">
            <div class="top-bar" style="background:{T['red']}"></div>
            <div class="kpi-label">Max DD · VaR95</div>
            <div class="kpi-val" style="color:{T['red']}">{m['max_dd']:.2f}%</div>
            <div class="kpi-sub neg">{m['var95']:.2f}%</div>
          </div>
          <div class="kpi-card">
            <div class="top-bar" style="background:{T['green']}"></div>
            <div class="kpi-label">Positive Months</div>
            <div class="kpi-val">{m['consistency']:.1f}%</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Rolling windows
        st.markdown('<div class="st-title">📈 Rolling Return Windows</div>', unsafe_allow_html=True)
        t1, t2, t3 = st.tabs(["1-Year Rolling", "3-Year Rolling", "Volatility Regime"])

        with t1:
            nav["roll1y"] = nav["nav"].pct_change(252) * 100
            above = nav["roll1y"].copy().where(nav["roll1y"] >= 0, other=np.nan)
            below = nav["roll1y"].copy().where(nav["roll1y"] < 0, other=np.nan)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=nav["date"], y=above, fill="tozeroy",
                                     fillcolor=_rgba(T["green"], 0.1),
                                     line=dict(color=T["green"], width=1.5), name="Positive"))
            fig.add_trace(go.Scatter(x=nav["date"], y=below, fill="tozeroy",
                                     fillcolor=_rgba(T["red"], 0.1),
                                     line=dict(color=T["red"], width=1.5), name="Negative"))
            fig.add_hline(y=0, line_color=T["muted"], line_dash="dash", line_width=0.8)
            atheme(fig, "1-Year Rolling Return (%)", h=360)
            fig.update_layout(yaxis_ticksuffix="%")
            st.plotly_chart(fig, use_container_width=True)

        with t2:
            nav["roll3y"] = ((1 + nav["nav"].pct_change(756)) ** (1/3) - 1) * 100
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=nav["date"], y=nav["roll3y"], fill="tozeroy",
                                      fillcolor=_rgba(T["cyan"], 0.06),
                                      line=dict(color=T["cyan"], width=1.8), name="3Y CAGR"))
            fig2.add_hline(y=6, line_color=T["gold"], line_dash="dot",
                           annotation_text="Risk-free 6%", annotation_font_color=T["gold"])
            atheme(fig2, "3-Year Rolling CAGR (%)", h=360)
            fig2.update_layout(yaxis_ticksuffix="%")
            st.plotly_chart(fig2, use_container_width=True)

        with t3:
            nav["rv30"]  = nav["rets"].rolling(30).std()  * np.sqrt(252) * 100
            nav["rv90"]  = nav["rets"].rolling(90).std()  * np.sqrt(252) * 100
            nav["rv252"] = nav["rets"].rolling(252).std() * np.sqrt(252) * 100
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=nav["date"], y=nav["rv30"],
                                      line=dict(color=T["orange"], width=1.2), name="30D Vol"))
            fig3.add_trace(go.Scatter(x=nav["date"], y=nav["rv90"],
                                      line=dict(color=T["gold"], width=1.5, dash="dot"), name="90D Vol"))
            fig3.add_trace(go.Scatter(x=nav["date"], y=nav["rv252"],
                                      line=dict(color=T["cyan"], width=2, dash="dash"), name="1Y Vol"))
            atheme(fig3, "Volatility Regime (Ann. %)", h=360)
            fig3.update_layout(yaxis_ticksuffix="%")
            st.plotly_chart(fig3, use_container_width=True)

        # Drawdown + Quartile
        st.markdown('<div class="st-title">📉 Drawdown Deep Dive</div>', unsafe_allow_html=True)
        cd1, cd2 = st.columns(2)
        with cd1:
            fig_dd = go.Figure()
            fig_dd.add_trace(go.Scatter(
                x=nav["date"], y=nav["dd"] * 100,
                fill="tozeroy", fillcolor=_rgba(T["red"], 0.08),
                line=dict(color=T["red"], width=1.5), name="Drawdown %"
            ))
            atheme(fig_dd, "Underwater Chart (%)", h=320)
            fig_dd.update_layout(yaxis_ticksuffix="%")
            st.plotly_chart(fig_dd, use_container_width=True)

        with cd2:
            q_labels = pd.qcut(nav["rets"].dropna(), q=4,
                               labels=["Q1 Worst", "Q2", "Q3", "Q4 Best"])
            nav_q = nav.dropna(subset=["rets"]).copy()
            nav_q["quartile"] = q_labels.values
            fig_q = px.violin(nav_q, y="rets", x="quartile", color="quartile",
                              color_discrete_map={"Q1 Worst": T["red"], "Q2": T["orange"],
                                                   "Q3": T["gold"], "Q4 Best": T["green"]},
                              box=True)
            atheme(fig_q, "Return Distribution by Quartile", h=320)
            fig_q.update_layout(showlegend=False, yaxis_tickformat=".2%")
            st.plotly_chart(fig_q, use_container_width=True)

        # Calendar heatmap
        st.markdown('<div class="st-title">📅 Calendar Return Heatmap</div>', unsafe_allow_html=True)
        nav["year"]  = nav["date"].dt.year
        nav["month"] = nav["date"].dt.month
        monthly_ret  = nav.groupby(["year", "month"]).apply(
            lambda g: (float(g["nav"].iloc[-1]) / float(g["nav"].iloc[0]) - 1) * 100
            if len(g) > 1 else 0.0
        ).reset_index(name="ret")
        pw = monthly_ret.pivot(index="year", columns="month", values="ret")
        mlabels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        pw.columns = [mlabels[c - 1] for c in pw.columns]
        fig_heat = px.imshow(pw,
                             color_continuous_scale=[[0, T["red"]], [0.5, T["s2"]], [1, T["green"]]],
                             color_continuous_midpoint=0, aspect="auto", text_auto=".1f")
        fig_heat.update_traces(textfont=dict(family="JetBrains Mono", size=9))
        atheme(fig_heat, "Monthly Returns (%) · Green = Positive · Red = Negative",
               h=max(300, len(pw) * 30 + 80))
        fig_heat.update_layout(
            coloraxis_colorbar=dict(title="%", tickfont=dict(family="JetBrains Mono", size=9))
        )
        st.plotly_chart(fig_heat, use_container_width=True)

        # Streak analysis
        st.markdown('<div class="st-title">🔁 Win / Loss Streak Analysis</div>', unsafe_allow_html=True)
        nav["win"]    = (nav["rets"] > 0).astype(int)
        nav["streak"] = (nav["win"] != nav["win"].shift()).cumsum()
        streaks = nav.groupby("streak").agg(
            start=("date","first"), end=("date","last"),
            win=("win","first"), length=("win","count")
        ).reset_index(drop=True)
        top_win  = streaks[streaks["win"] == 1].nlargest(5, "length")
        top_loss = streaks[streaks["win"] == 0].nlargest(5, "length")

        sw1, sw2 = st.columns(2)
        with sw1:
            st.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;'
                        f'color:{T["green"]};letter-spacing:1.5px;margin-bottom:0.5rem;">'
                        f'🟢 TOP WINNING STREAKS</div>', unsafe_allow_html=True)
            for _, row in top_win.iterrows():
                st.markdown(f"""
                <div class="fund-row" style="border-color:{T['green']}33;">
                  <span style="color:{T['green']};font-size:1rem;font-family:'Orbitron',monospace;">
                    {int(row['length'])} days</span>
                  <span style="color:{T['muted']};">
                    {row['start'].strftime('%d %b %y')} → {row['end'].strftime('%d %b %y')}</span>
                </div>""", unsafe_allow_html=True)

        with sw2:
            st.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;'
                        f'color:{T["red"]};letter-spacing:1.5px;margin-bottom:0.5rem;">'
                        f'🔴 TOP LOSING STREAKS</div>', unsafe_allow_html=True)
            for _, row in top_loss.iterrows():
                st.markdown(f"""
                <div class="fund-row" style="border-color:{T['red']}33;">
                  <span style="color:{T['red']};font-size:1rem;font-family:'Orbitron',monospace;">
                    {int(row['length'])} days</span>
                  <span style="color:{T['muted']};">
                    {row['start'].strftime('%d %b %y')} → {row['end'].strftime('%d %b %y')}</span>
                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# MODULE 4 · PORTFOLIO BUILDER
# ══════════════════════════════════════════════════════
elif "Portfolio Builder" in option:
    st.markdown('<div class="st-title">🔀 Portfolio Builder</div>', unsafe_allow_html=True)
    st.markdown('<div class="ib">Build a multi-fund portfolio, set weights, visualise blended performance.</div>',
                unsafe_allow_html=True)
    need_schemes()

    selected = st.multiselect("Add Funds to Portfolio (2–6)", sorted(scheme_names.keys()), max_selections=6)

    if len(selected) < 2:
        st.markdown('<div class="ib">Select at least 2 funds to build a portfolio.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="st-title">⚙️ Allocation Weights (%)</div>', unsafe_allow_html=True)
        weights = []
        wcols   = st.columns(len(selected))
        for i, (name, col) in enumerate(zip(selected, wcols)):
            with col:
                dw = round(100 / len(selected), 1)
                w  = st.number_input(
                    (name[:20] + "…") if len(name) > 20 else name,
                    min_value=0.0, max_value=100.0, value=dw, step=5.0, key=f"w_{i}"
                )
                weights.append(w)

        total_w = sum(weights)
        if abs(total_w - 100) > 0.5:
            st.markdown(f'<div class="wb">⚠ Weights sum to {total_w:.1f}%. Adjust to 100%.</div>',
                        unsafe_allow_html=True)
        else:
            period  = st.radio("Backtest Period", ["6M", "1Y", "3Y", "Max"], index=2, horizontal=True)
            cutoffs = {"6M": 182, "1Y": 365, "3Y": 1095, "Max": 99999}

            navs = {}
            with st.spinner("Fetching fund data…"):
                for name in selected:
                    df = fetch_nav(scheme_names[name])
                    if not df.empty:
                        navs[name] = df

            if len(navs) < 2:
                st.markdown('<div class="wb">Could not fetch enough fund data.</div>', unsafe_allow_html=True)
            else:
                cut    = min(v["date"].max() for v in navs.values()) - pd.Timedelta(days=cutoffs[period])
                normed = pd.DataFrame()
                for name, df in navs.items():
                    s = df[df["date"] >= cut].set_index("date")["nav"]
                    if len(s) > 1 and float(s.iloc[0]) != 0:
                        normed[name] = (s / float(s.iloc[0])) * 100
                normed = normed.dropna()

                if normed.empty:
                    st.markdown('<div class="wb">No overlapping data for selected period.</div>', unsafe_allow_html=True)
                else:
                    w_arr = np.array([weights[selected.index(n)] / 100.0 for n in navs.keys()])
                    normed["⚡ Portfolio"] = normed[list(navs.keys())].values @ w_arr * 100 / 100

                    colors_l = [T["cyan"], T["gold"], T["green"], T["red"], T["violet"], T["orange"]]
                    fig = go.Figure()
                    for i, col in enumerate([c for c in normed.columns if "Portfolio" not in c]):
                        fig.add_trace(go.Scatter(
                            x=normed.index, y=normed[col], name=col[:30], opacity=0.55,
                            line=dict(color=colors_l[i % len(colors_l)], width=1.2, dash="dot")
                        ))
                    fig.add_trace(go.Scatter(
                        x=normed.index, y=normed["⚡ Portfolio"],
                        name="⚡ Portfolio (Blended)",
                        line=dict(color=T["cyan"], width=3),
                        fill="tozeroy", fillcolor=_rgba(T["cyan"], 0.04)
                    ))
                    fig.add_hline(y=100, line_color=T["muted"], line_dash="dash", line_width=0.8)
                    atheme(fig, f"Blended Portfolio · Base=100 · {period}", h=430)
                    st.plotly_chart(fig, use_container_width=True)

                    cpie, cstats = st.columns([1, 2])
                    with cpie:
                        fig_pie = go.Figure(go.Pie(
                            labels=[n[:25] for n in navs.keys()],
                            values=w_arr * 100, hole=0.55,
                            marker=dict(colors=colors_l[:len(navs)],
                                        line=dict(color=T["bg"], width=2)),
                            textfont=dict(family="JetBrains Mono", size=9),
                            textinfo="label+percent"
                        ))
                        fig_pie.update_layout(
                            paper_bgcolor=T["s1"], height=300, showlegend=False,
                            margin=dict(l=10, r=10, t=40, b=10),
                            title=dict(text="Allocation",
                                       font=dict(family="Orbitron", size=12, color=T["text"]))
                        )
                        st.plotly_chart(fig_pie, use_container_width=True)

                    with cstats:
                        pr   = normed["⚡ Portfolio"].pct_change().dropna()
                        p_ar = float(((1 + pr.mean()) ** 252 - 1) * 100)
                        p_v  = float(pr.std() * np.sqrt(252) * 100)
                        p_sh = float((p_ar / 100 - 0.06) / (p_v / 100)) if p_v else float("nan")
                        p_r  = float((normed["⚡ Portfolio"].iloc[-1] / 100 - 1) * 100)
                        p_dd = float(((normed["⚡ Portfolio"] / normed["⚡ Portfolio"].cummax()) - 1).min() * 100)

                        rc = T["green"] if p_r >= 0 else T["red"]
                        st.markdown(f"""
                        <div class="kpi-grid" style="grid-template-columns:repeat(2,1fr);">
                          <div class="kpi-card">
                            <div class="top-bar" style="background:{rc}"></div>
                            <div class="kpi-label">Portfolio Return ({period})</div>
                            <div class="kpi-val" style="color:{rc};">{p_r:+.2f}%</div>
                          </div>
                          <div class="kpi-card">
                            <div class="top-bar" style="background:{T['gold']}"></div>
                            <div class="kpi-label">Ann. Return</div>
                            <div class="kpi-val">{p_ar:+.2f}%</div>
                          </div>
                          <div class="kpi-card">
                            <div class="top-bar" style="background:{T['cyan']}"></div>
                            <div class="kpi-label">Sharpe Ratio</div>
                            <div class="kpi-val">{p_sh:.2f}</div>
                            <div class="kpi-sub">Ann. Vol: {p_v:.2f}%</div>
                          </div>
                          <div class="kpi-card">
                            <div class="top-bar" style="background:{T['red']}"></div>
                            <div class="kpi-label">Max Drawdown</div>
                            <div class="kpi-val" style="color:{T['red']}">{p_dd:.2f}%</div>
                          </div>
                        </div>""", unsafe_allow_html=True)

                    # Correlation heatmap between funds
                    st.markdown('<div class="st-title">🔗 Fund Correlation Matrix</div>',
                                unsafe_allow_html=True)
                    rets_df = normed[[c for c in normed.columns if "Portfolio" not in c]].pct_change().dropna()
                    if len(rets_df.columns) >= 2:
                        corr = rets_df.corr()
                        fig_c = px.imshow(
                            corr, text_auto=".2f",
                            color_continuous_scale=[[0, T["red"]], [0.5, T["s2"]], [1, T["cyan"]]],
                            color_continuous_midpoint=0, zmin=-1, zmax=1
                        )
                        fig_c.update_traces(textfont=dict(family="JetBrains Mono", size=10))
                        atheme(fig_c, "Return Correlation (lower = better diversification)", h=350)
                        fig_c.update_layout(
                            coloraxis_colorbar=dict(tickfont=dict(family="JetBrains Mono", size=9))
                        )
                        st.plotly_chart(fig_c, use_container_width=True)


# ══════════════════════════════════════════════════════
# MODULE 5 · CATEGORY RANKER
# ══════════════════════════════════════════════════════
elif "Category Ranker" in option:
    st.markdown('<div class="st-title">🎯 Category Ranker</div>', unsafe_allow_html=True)
    st.markdown('<div class="ib">Filter by keyword · Rank by metric · Spot winners instantly</div>',
                unsafe_allow_html=True)
    need_schemes()

    cc1, cc2 = st.columns([2, 1])
    with cc1:
        keyword = st.text_input("Filter keyword (e.g. Bluechip, Midcap, Flexi, HDFC)", "Bluechip")
    with cc2:
        rank_by = st.selectbox("Rank By", ["1Y Return", "Sharpe", "Ann. Return", "Max DD", "Volatility"])

    max_funds = st.slider("Max Funds to Analyse", 5, 30, 12)

    if keyword:
        candidates = [n for n in scheme_names if keyword.lower() in n.lower()][:max_funds * 3]
        if not candidates:
            st.markdown(f'<div class="wb">No schemes matched "{keyword}".</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ib">Analysing up to {max_funds} funds matching '
                        f'<b>"{keyword}"</b> ({len(candidates)} candidates)…</div>',
                        unsafe_allow_html=True)
            rows    = []
            bar     = st.progress(0, text="Fetching…")
            fetched = 0
            for name in candidates:
                if fetched >= max_funds:
                    break
                nav = fetch_nav(scheme_names[name])
                if nav.empty or len(nav) < 60:
                    continue
                m = nav_metrics(nav)
                if not m:
                    continue
                rows.append({
                    "Fund": name[:50],
                    "NAV (₹)": f"₹{m['cur']:.2f}",
                    "1D%": f"{m['chg1d']:+.3f}%",
                    "1Y Return":   m.get("ret1y"),
                    "Ann. Return": m["ann_r"],
                    "Sharpe":      m["sharpe"],
                    "Volatility":  m["vol"],
                    "Max DD":      m["max_dd"],
                    "Consistency": m["consistency"],
                })
                fetched += 1
                bar.progress(fetched / max_funds, text=f"{fetched}/{max_funds}")
            bar.empty()

            if not rows:
                st.markdown('<div class="wb">Could not compute metrics.</div>', unsafe_allow_html=True)
            else:
                rank_map = {
                    "1Y Return":   ("1Y Return",   False),
                    "Sharpe":      ("Sharpe",       False),
                    "Ann. Return": ("Ann. Return",  False),
                    "Max DD":      ("Max DD",       True),
                    "Volatility":  ("Volatility",   True),
                }
                sc, asc = rank_map[rank_by]
                df_rank = pd.DataFrame(rows).sort_values(sc, ascending=asc).reset_index(drop=True)
                df_rank.insert(0, "Rank", range(1, len(df_rank) + 1))

                plot_v = df_rank[sc].tolist()
                bar_c  = [T["green"] if (v or 0) >= 0 else T["red"] for v in plot_v]
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    y=df_rank["Fund"].apply(lambda x: x[:38]),
                    x=plot_v, orientation="h",
                    marker=dict(color=bar_c),
                    text=[f"{v:.2f}" if v is not None else "—" for v in plot_v],
                    textposition="inside",
                    textfont=dict(family="JetBrains Mono", size=9)
                ))
                atheme(fig, f"Ranking by {rank_by} — {keyword}", h=max(350, len(df_rank) * 28))
                fig.update_layout(yaxis=dict(tickfont=dict(size=9), autorange="reversed"))
                st.plotly_chart(fig, use_container_width=True)

                # Risk-Return scatter
                vs = df_rank.dropna(subset=["Volatility", "Ann. Return"])
                if not vs.empty:
                    fig2 = px.scatter(
                        vs, x="Volatility", y="Ann. Return",
                        text=vs["Fund"].apply(lambda x: x[:20]),
                        color="Sharpe",
                        color_continuous_scale=[[0, T["red"]], [0.5, T["gold"]], [1, T["green"]]],
                        size_max=14,
                    )
                    fig2.update_traces(
                        textposition="top center",
                        textfont=dict(family="JetBrains Mono", size=8, color=T["muted"]),
                        marker=dict(size=10, line=dict(color=T["border"], width=1))
                    )
                    fig2.add_hline(y=0, line_color=T["muted"], line_dash="dash", line_width=0.8)
                    atheme(fig2, "Risk–Return Matrix (colour = Sharpe Ratio)", h=400)
                    fig2.update_layout(
                        coloraxis_colorbar=dict(
                            title="Sharpe",
                            tickfont=dict(family="JetBrains Mono", size=9)
                        )
                    )
                    st.plotly_chart(fig2, use_container_width=True)

                st.markdown('<div class="st-title">📋 Full Rankings</div>', unsafe_allow_html=True)
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}
                for _, row in df_rank.iterrows():
                    rn    = int(row["Rank"])
                    icon  = medal.get(rn, f"#{rn:02d}")
                    r1y   = row["1Y Return"]
                    rc    = T["green"] if (r1y or 0) >= 0 else T["red"]
                    st.markdown(f"""
                    <div class="rank-row">
                      <div class="rank-num" style="color:{T['cyan']}">{icon}</div>
                      <div style="flex:1;font-size:0.78rem;color:{T['text']}">{row['Fund'][:45]}</div>
                      <div style="min-width:70px;text-align:right;color:{rc}">
                        {f"{r1y:+.2f}%" if r1y is not None else "—"}</div>
                      <div style="min-width:60px;text-align:right;color:{T['gold']}">
                        S:{row['Sharpe']:.2f}</div>
                      <div style="min-width:70px;text-align:right;color:{T['muted']}">
                        {row['NAV (₹)']}</div>
                    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# ★ NEW MODULE 6 · MARKET PULSE
# ══════════════════════════════════════════════════════
elif "Market Pulse" in option:
    st.markdown('<div class="st-title">📊 Market Pulse — Live Fund Snapshot</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="ib">Scan top AMC funds in real-time · Daily movers · Breadth indicator · Momentum map</div>',
        unsafe_allow_html=True
    )
    need_schemes()

    POPULAR_SEEDS = [
        "ICICI Prudential Bluechip Fund - Growth",
        "SBI Blue Chip Fund - Regular Plan - Growth",
        "HDFC Top 100 Fund - Growth Option",
        "Axis Bluechip Fund - Growth",
        "Mirae Asset Large Cap Fund - Regular Plan - Growth",
        "HDFC Mid-Cap Opportunities Fund - Growth",
        "SBI Small Cap Fund - Regular Plan - Growth",
        "Nippon India Small Cap Fund - Growth",
        "Axis Midcap Fund - Growth",
        "Kotak Emerging Equity Fund - Growth",
        "Parag Parikh Flexi Cap Fund - Regular Plan - Growth",
        "HDFC Flexi Cap Fund - Growth",
    ]

    amc_kw = st.text_input("Filter by AMC / keyword (leave blank for default popular funds)", "")
    if amc_kw.strip():
        seeds = [n for n in scheme_names if amc_kw.lower() in n.lower()][:20]
    else:
        seeds = [n for n in POPULAR_SEEDS if n in scheme_names]

    if not seeds:
        st.markdown('<div class="wb">No matching funds found. Try a different keyword.</div>',
                    unsafe_allow_html=True)
        st.stop()

    pulse_data = []
    bar = st.progress(0, text="Scanning funds…")
    for i, name in enumerate(seeds):
        nav = fetch_nav(scheme_names[name])
        bar.progress((i + 1) / len(seeds), text=f"Scanning {i+1}/{len(seeds)}…")
        if nav.empty or len(nav) < 5:
            continue
        m = nav_metrics(nav)
        if not m:
            continue
        pulse_data.append({
            "name":       name,
            "short":      name[:35],
            "nav":        m["cur"],
            "chg1d":      m["chg1d"],
            "ret1m":      m.get("ret1m"),
            "ret3m":      m.get("ret3m"),
            "ret1y":      m.get("ret1y"),
            "sharpe":     m["sharpe"],
            "vol":        m["vol"],
            "max_dd":     m["max_dd"],
            "consist":    m["consistency"],
        })
    bar.empty()

    if not pulse_data:
        st.markdown('<div class="wb">Could not fetch any fund data.</div>', unsafe_allow_html=True)
        st.stop()

    pdf = pd.DataFrame(pulse_data)

    # ── Market Breadth Banner ──
    gainers   = int((pdf["chg1d"] > 0).sum())
    losers    = int((pdf["chg1d"] < 0).sum())
    unch      = len(pdf) - gainers - losers
    breadth   = gainers / len(pdf) * 100
    b_color   = T["green"] if breadth >= 60 else T["gold"] if breadth >= 40 else T["red"]
    b_label   = "BULLISH" if breadth >= 60 else "NEUTRAL" if breadth >= 40 else "BEARISH"

    st.markdown(f"""
    <div style="background:{T['card']};border:1px solid {T['border']};border-radius:10px;
                padding:1rem 1.5rem;margin-bottom:1.2rem;
                display:flex;align-items:center;justify-content:space-between;">
      <div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.6rem;
                    color:{T['muted']};letter-spacing:2px;text-transform:uppercase;">
          MARKET BREADTH
        </div>
        <div style="font-family:'Orbitron',monospace;font-size:1.6rem;
                    font-weight:900;color:{b_color};text-shadow:0 0 20px {b_color}66;
                    margin-top:3px;">{b_label}</div>
      </div>
      <div style="display:flex;gap:2rem;font-family:'JetBrains Mono',monospace;font-size:0.75rem;">
        <div style="text-align:center;">
          <div style="color:{T['green']};font-size:1.4rem;font-family:'Orbitron',monospace;">
            {gainers}</div>
          <div style="color:{T['muted']};">GAINERS</div>
        </div>
        <div style="text-align:center;">
          <div style="color:{T['red']};font-size:1.4rem;font-family:'Orbitron',monospace;">
            {losers}</div>
          <div style="color:{T['muted']};">LOSERS</div>
        </div>
        <div style="text-align:center;">
          <div style="color:{T['muted']};font-size:1.4rem;font-family:'Orbitron',monospace;">
            {unch}</div>
          <div style="color:{T['muted']};">FLAT</div>
        </div>
        <div style="text-align:center;">
          <div style="color:{b_color};font-size:1.4rem;font-family:'Orbitron',monospace;">
            {breadth:.0f}%</div>
          <div style="color:{T['muted']};">BULLS</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Top Gainers / Losers ──
    st.markdown('<div class="st-title">🚀 Today\'s Top Movers</div>', unsafe_allow_html=True)
    tg, tl = st.columns(2)

    top_g = pdf.nlargest(5, "chg1d")
    top_l = pdf.nsmallest(5, "chg1d")

    with tg:
        st.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;'
                    f'color:{T["green"]};letter-spacing:1.5px;margin-bottom:0.5rem;">'
                    f'🟢 TOP GAINERS TODAY</div>', unsafe_allow_html=True)
        for _, r in top_g.iterrows():
            st.markdown(f"""
            <div class="fund-row" style="border-color:{T['green']}33;">
              <span style="color:{T['text']};flex:1;font-size:0.75rem;">{r['short']}</span>
              <span style="color:{T['green']};font-family:'Orbitron',monospace;font-size:0.9rem;">
                ▲ {r['chg1d']:+.3f}%</span>
              <span style="color:{T['muted']};margin-left:12px;">₹{r['nav']:.2f}</span>
            </div>""", unsafe_allow_html=True)

    with tl:
        st.markdown(f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;'
                    f'color:{T["red"]};letter-spacing:1.5px;margin-bottom:0.5rem;">'
                    f'🔴 TOP LOSERS TODAY</div>', unsafe_allow_html=True)
        for _, r in top_l.iterrows():
            st.markdown(f"""
            <div class="fund-row" style="border-color:{T['red']}33;">
              <span style="color:{T['text']};flex:1;font-size:0.75rem;">{r['short']}</span>
              <span style="color:{T['red']};font-family:'Orbitron',monospace;font-size:0.9rem;">
                ▼ {abs(r['chg1d']):.3f}%</span>
              <span style="color:{T['muted']};margin-left:12px;">₹{r['nav']:.2f}</span>
            </div>""", unsafe_allow_html=True)

    # ── 1-Day Change Waterfall ──
    st.markdown('<div class="st-title">📉 Daily Change Waterfall</div>', unsafe_allow_html=True)
    pdf_s = pdf.sort_values("chg1d", ascending=False)
    fig_wf = go.Figure()
    fig_wf.add_trace(go.Bar(
        x=pdf_s["short"],
        y=pdf_s["chg1d"],
        marker_color=[T["green"] if v >= 0 else T["red"] for v in pdf_s["chg1d"]],
        text=[f"{v:+.3f}%" for v in pdf_s["chg1d"]],
        textposition="outside",
        textfont=dict(family="JetBrains Mono", size=9)
    ))
    fig_wf.add_hline(y=0, line_color=T["muted"], line_dash="dash", line_width=0.8)
    atheme(fig_wf, "1-Day NAV Change (%) — All Scanned Funds", h=380)
    fig_wf.update_layout(
        xaxis=dict(tickangle=-35, tickfont=dict(size=8)),
        yaxis_ticksuffix="%"
    )
    st.plotly_chart(fig_wf, use_container_width=True)

    # ── Momentum Heatmap (1D / 1M / 3M / 1Y) ──
    st.markdown('<div class="st-title">🌡️ Multi-Period Momentum Heatmap</div>', unsafe_allow_html=True)
    heat_df = pdf[["short", "chg1d", "ret1m", "ret3m", "ret1y"]].copy()
    heat_df.columns = ["Fund", "1D", "1M", "3M", "1Y"]
    heat_df = heat_df.set_index("Fund")
    fig_mh = px.imshow(
        heat_df,
        color_continuous_scale=[[0, T["red"]], [0.5, T["s2"]], [1, T["green"]]],
        color_continuous_midpoint=0,
        text_auto=".1f",
        aspect="auto"
    )
    fig_mh.update_traces(textfont=dict(family="JetBrains Mono", size=9))
    atheme(fig_mh, "Return Heatmap (%) · 1D / 1M / 3M / 1Y", h=max(300, len(pdf) * 28 + 80))
    fig_mh.update_layout(
        coloraxis_colorbar=dict(title="%", tickfont=dict(family="JetBrains Mono", size=9))
    )
    st.plotly_chart(fig_mh, use_container_width=True)

    # ── Risk vs Return bubble chart ──
    st.markdown('<div class="st-title">🫧 Risk vs Return Bubble Map</div>', unsafe_allow_html=True)
    pv = pdf.dropna(subset=["vol", "ret1y"])
    if not pv.empty:
        fig_bub = px.scatter(
            pv, x="vol", y="ret1y",
            size=pv["consist"].clip(lower=1),
            color="sharpe",
            text=pv["short"].apply(lambda x: x[:18]),
            color_continuous_scale=[[0, T["red"]], [0.5, T["gold"]], [1, T["cyan"]]],
            size_max=40,
            hover_data={"vol": ":.2f", "ret1y": ":.2f", "sharpe": ":.2f", "consist": ":.1f"}
        )
        fig_bub.update_traces(
            textposition="top center",
            textfont=dict(family="JetBrains Mono", size=8, color=T["muted"]),
            marker=dict(line=dict(color=T["border"], width=1))
        )
        fig_bub.add_hline(y=0, line_color=T["muted"], line_dash="dash", line_width=0.8)
        atheme(fig_bub, "Volatility vs 1Y Return · Bubble = Consistency · Colour = Sharpe", h=430)
        fig_bub.update_layout(
            xaxis_title="Annualised Volatility (%)",
            yaxis_title="1-Year Return (%)",
            coloraxis_colorbar=dict(title="Sharpe",
                                    tickfont=dict(family="JetBrains Mono", size=9))
        )
        st.plotly_chart(fig_bub, use_container_width=True)


# ══════════════════════════════════════════════════════
# ★ NEW MODULE 7 · SMART SCREENER
# ══════════════════════════════════════════════════════
elif "Smart Screener" in option:
    st.markdown('<div class="st-title">💡 Smart Screener — Multi-Criterion Fund Filter</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="ib">Set thresholds across Return · Sharpe · Drawdown · Volatility · Consistency '
        'and instantly surface funds that meet your investment criteria.</div>',
        unsafe_allow_html=True
    )
    need_schemes()

    with st.expander("⚙️ SCREENING CRITERIA", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            min_ret1y   = st.slider("Min 1Y Return (%)", -20.0, 60.0, 10.0, 1.0)
            max_vol     = st.slider("Max Volatility (%)", 5.0,  50.0, 25.0, 1.0)
        with c2:
            min_sharpe  = st.slider("Min Sharpe Ratio",  -1.0, 3.0,   0.5, 0.1)
            max_dd      = st.slider("Max Drawdown (%))", -60.0, 0.0, -15.0, 1.0)
        with c3:
            min_consist = st.slider("Min Consistency (%)",0.0, 100.0, 55.0, 5.0)
            kw_filter   = st.text_input("Keyword filter (optional)", "")
        max_scan = st.slider("Max funds to scan", 20, 200, 80, 10)

    if st.button("🔍 RUN SCREENER", use_container_width=True):
        candidates = list(scheme_names.keys())
        if kw_filter.strip():
            candidates = [n for n in candidates if kw_filter.lower() in n.lower()]
        candidates = candidates[:max_scan]

        results = []
        bar = st.progress(0, text="Screening…")
        for i, name in enumerate(candidates):
            nav = fetch_nav(scheme_names[name])
            bar.progress((i + 1) / len(candidates), text=f"{i+1}/{len(candidates)}")
            if nav.empty or len(nav) < 60:
                continue
            m = nav_metrics(nav)
            if not m:
                continue
            r1y = m.get("ret1y") or -99
            if (r1y          >= min_ret1y and
                m["vol"]     <= max_vol   and
                m["sharpe"]  >= min_sharpe and
                m["max_dd"]  >= max_dd    and
                m["consistency"] >= min_consist):
                grade, gcolor, _ = grade_fund(m)
                results.append({
                    "Fund":        name[:50],
                    "Grade":       grade,
                    "_gcolor":     gcolor,
                    "NAV":         f"₹{m['cur']:.2f}",
                    "1D%":         m["chg1d"],
                    "1Y Return":   r1y,
                    "Ann. Return": m["ann_r"],
                    "Sharpe":      m["sharpe"],
                    "Volatility":  m["vol"],
                    "Max DD":      m["max_dd"],
                    "Consistency": m["consistency"],
                })
        bar.empty()

        if not results:
            st.markdown('<div class="wb">No funds passed all criteria. Try relaxing the filters.</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="ib">✓ <b>{len(results)}</b> funds passed all criteria '
                f'out of {len(candidates)} scanned.</div>',
                unsafe_allow_html=True
            )
            rdf = pd.DataFrame(results).sort_values("Sharpe", ascending=False).reset_index(drop=True)

            # Grade distribution bar
            grade_counts = rdf["Grade"].value_counts().reset_index()
            grade_counts.columns = ["Grade", "Count"]
            grade_order   = ["A+", "A", "B+", "B", "C", "D"]
            grade_colors  = {
                "A+": T["cyan"], "A": T["green"], "B+": T["gold"],
                "B": T["gold"],  "C": T["orange"], "D": T["red"]
            }
            grade_counts = grade_counts[grade_counts["Grade"].isin(grade_order)]
            grade_counts["color"] = grade_counts["Grade"].map(grade_colors)
            grade_counts = grade_counts.sort_values(
                "Grade", key=lambda x: x.map({g: i for i, g in enumerate(grade_order)})
            )

            gc1, gc2 = st.columns([1, 2])
            with gc1:
                fig_gd = go.Figure()
                fig_gd.add_trace(go.Bar(
                    x=grade_counts["Grade"], y=grade_counts["Count"],
                    marker_color=grade_counts["color"].tolist(),
                    text=grade_counts["Count"],
                    textposition="outside",
                    textfont=dict(family="JetBrains Mono", size=11)
                ))
                atheme(fig_gd, "Grade Distribution", h=280)
                st.plotly_chart(fig_gd, use_container_width=True)

            with gc2:
                vs = rdf.dropna(subset=["Volatility", "1Y Return"])
                if not vs.empty:
                    fig_sc = px.scatter(
                        vs, x="Volatility", y="1Y Return",
                        color="Sharpe",
                        text=vs["Fund"].apply(lambda x: x[:16]),
                        color_continuous_scale=[[0, T["red"]], [0.5, T["gold"]], [1, T["cyan"]]],
                        size_max=14
                    )
                    fig_sc.update_traces(
                        textposition="top center",
                        textfont=dict(family="JetBrains Mono", size=8, color=T["muted"]),
                        marker=dict(size=9, line=dict(color=T["border"], width=0.8))
                    )
                    fig_sc.add_hline(y=0, line_color=T["muted"], line_dash="dash", line_width=0.7)
                    atheme(fig_sc, "Screened Funds — Risk vs Return", h=280)
                    fig_sc.update_layout(
                        coloraxis_colorbar=dict(
                            title="Sharpe",
                            tickfont=dict(family="JetBrains Mono", size=9)
                        )
                    )
                    st.plotly_chart(fig_sc, use_container_width=True)

            # Parallel coordinates — multi-metric view
            st.markdown('<div class="st-title">🔬 Multi-Metric Parallel View</div>',
                        unsafe_allow_html=True)
            pc_df = rdf[["Fund","1Y Return","Ann. Return","Sharpe","Volatility",
                          "Max DD","Consistency"]].copy()
            fig_pc = go.Figure(go.Parcoords(
                line=dict(
                    color=pc_df["Sharpe"],
                    colorscale=[[0, T["red"]], [0.5, T["gold"]], [1, T["cyan"]]],
                    showscale=True,
                    cmin=float(pc_df["Sharpe"].min()),
                    cmax=float(pc_df["Sharpe"].max()),
                    colorbar=dict(
                        title="Sharpe",
                        tickfont=dict(family="JetBrains Mono", size=9),
                        titlefont=dict(family="JetBrains Mono", size=9)
                    )
                ),
                dimensions=[
                    dict(label="1Y Ret %",    values=pc_df["1Y Return"]),
                    dict(label="Ann. Ret %",  values=pc_df["Ann. Return"]),
                    dict(label="Sharpe",      values=pc_df["Sharpe"]),
                    dict(label="Vol %",       values=pc_df["Volatility"], range=[pc_df["Volatility"].max(), pc_df["Volatility"].min()]),
                    dict(label="Max DD %",    values=pc_df["Max DD"],     range=[pc_df["Max DD"].min(), 0]),
                    dict(label="Consist %",   values=pc_df["Consistency"]),
                ]
            ))
            fig_pc.update_layout(
                paper_bgcolor=T["s1"], plot_bgcolor=T["bg"],
                font=dict(family="JetBrains Mono", color=T["muted"], size=10),
                height=380,
                title=dict(text="Parallel Coordinates — Each Line = One Fund",
                           font=dict(family="Orbitron", size=12, color=T["text"]))
            )
            st.plotly_chart(fig_pc, use_container_width=True)

            # Result rows
            st.markdown('<div class="st-title">📋 Screened Fund List</div>', unsafe_allow_html=True)
            for _, row in rdf.iterrows():
                gc   = row["_gcolor"]
                r1y  = row["1Y Return"]
                rc   = T["green"] if r1y >= 0 else T["red"]
                d1   = row["1D%"]
                dc   = T["green"] if d1 >= 0 else T["red"]
                st.markdown(f"""
                <div class="rank-row" style="justify-content:space-between;">
                  <div style="font-family:'Orbitron',monospace;font-weight:700;
                              color:{gc};min-width:36px;font-size:0.9rem;">{row['Grade']}</div>
                  <div style="flex:1;font-size:0.76rem;color:{T['text']};padding:0 10px;">
                    {row['Fund'][:44]}</div>
                  <div style="min-width:68px;text-align:right;color:{rc};font-size:0.78rem;">
                    {r1y:+.2f}% 1Y</div>
                  <div style="min-width:55px;text-align:right;color:{T['gold']};font-size:0.78rem;">
                    S:{row['Sharpe']:.2f}</div>
                  <div style="min-width:60px;text-align:right;color:{dc};font-size:0.75rem;">
                    {d1:+.3f}% 1D</div>
                  <div style="min-width:65px;text-align:right;color:{T['muted']};font-size:0.75rem;">
                    {row['NAV']}</div>
                </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<div class="ib">Set your criteria above and press <b>RUN SCREENER</b>.</div>',
                    unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# ★ NEW MODULE 8 · NAV WATCHLIST
# ══════════════════════════════════════════════════════
elif "Watchlist" in option:
    st.markdown('<div class="st-title">⚡ NAV Watchlist — Personal Fund Tracker</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="ib">Add funds to your watchlist · Live NAV · Sparklines · '
        'Return badges · Multi-period tracker</div>',
        unsafe_allow_html=True
    )
    need_schemes()

    # Session-state watchlist
    if "watchlist" not in st.session_state:
        st.session_state.watchlist = []

    ca, cb = st.columns([3, 1])
    with ca:
        add_fund = st.selectbox("Add fund to watchlist", [""] + sorted(scheme_names.keys()),
                                key="wl_add")
    with cb:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ ADD", use_container_width=True) and add_fund:
            if add_fund not in st.session_state.watchlist:
                st.session_state.watchlist.append(add_fund)
                st.rerun()

    if st.session_state.watchlist:
        rem = st.selectbox("Remove fund", [""] + st.session_state.watchlist, key="wl_rem")
        if st.button("➖ REMOVE", use_container_width=False) and rem:
            st.session_state.watchlist.remove(rem)
            st.rerun()

    if not st.session_state.watchlist:
        st.markdown('<div class="ib">Add funds above to start your watchlist.</div>',
                    unsafe_allow_html=True)
    else:
        period_wl  = st.radio("Sparkline period", ["1M", "3M", "6M", "1Y"], index=2, horizontal=True)
        cutoffs_wl = {"1M": 30, "3M": 90, "6M": 182, "1Y": 365}

        st.markdown('<div class="st-title">📡 Live Watchlist</div>', unsafe_allow_html=True)

        wl_data = []
        for fname in st.session_state.watchlist:
            if fname not in scheme_names:
                continue
            nav = fetch_nav(scheme_names[fname])
            if nav.empty:
                continue
            m = nav_metrics(nav)
            if not m:
                continue

            cut  = nav["date"].max() - pd.Timedelta(days=cutoffs_wl[period_wl])
            filt = nav[nav["date"] >= cut]

            # Mini sparkline
            spark_y = filt["nav"].tolist()
            s_color = T["green"] if (spark_y[-1] >= spark_y[0] if len(spark_y) > 1 else True) else T["red"]

            fig_sp = go.Figure()
            fig_sp.add_trace(go.Scatter(
                y=spark_y, mode="lines",
                line=dict(color=s_color, width=1.5),
                fill="tozeroy", fillcolor=_rgba(s_color, 0.07)
            ))
            fig_sp.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                height=65, margin=dict(l=0, r=0, t=0, b=0),
                xaxis=dict(visible=False), yaxis=dict(visible=False),
                showlegend=False
            )

            grade, gcolor, _ = grade_fund(m)
            wl_data.append((fname, m, fig_sp, grade, gcolor, s_color))

        for fname, m, fig_sp, grade, gcolor, s_color in wl_data:
            r1y = m.get("ret1y") or 0
            r1m = m.get("ret1m") or 0
            rc  = T["green"] if r1y >= 0 else T["red"]
            dc  = T["green"] if m["chg1d"] >= 0 else T["red"]
            dsign = "▲" if m["chg1d"] >= 0 else "▼"

            with st.container():
                st.markdown(f"""
                <div class="watch-card">
                  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:1rem;">
                    <div style="flex:1;min-width:0;">
                      <div style="font-family:'Rajdhani',sans-serif;font-weight:600;
                                  font-size:0.9rem;color:{T['text']};
                                  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                        {fname[:55]}</div>
                      <div style="display:flex;gap:1.5rem;margin-top:0.5rem;
                                  font-family:'JetBrains Mono',monospace;font-size:0.7rem;
                                  flex-wrap:wrap;">
                        <span>NAV &nbsp;<b style="color:{T['cyan']};font-size:0.9rem;">
                          ₹{m['cur']:.4f}</b></span>
                        <span style="color:{dc}">{dsign} {abs(m['chg1d']):.3f}% 1D</span>
                        <span style="color:{rc}">{r1y:+.2f}% 1Y</span>
                        <span style="color:{T['gold']}">{r1m:+.2f}% 1M</span>
                        <span style="color:{T['muted']}">S:{m['sharpe']:.2f}</span>
                        <span style="color:{T['muted']}">Vol:{m['vol']:.1f}%</span>
                        <span style="color:{gcolor};font-family:'Orbitron',monospace;
                                     font-weight:700;">{grade}</span>
                      </div>
                    </div>
                    <div style="min-width:160px;max-width:200px;">
                """, unsafe_allow_html=True)
                st.plotly_chart(fig_sp, use_container_width=True, key=f"sp_{fname[:20]}")
                st.markdown("</div></div></div>", unsafe_allow_html=True)

        # ── Watchlist Comparison Chart ──
        if len(wl_data) >= 2:
            st.markdown('<div class="st-title">📊 Watchlist Performance Comparison</div>',
                        unsafe_allow_html=True)
            colors_wl = [T["cyan"], T["gold"], T["green"], T["red"], T["violet"], T["orange"]]
            fig_cmp = go.Figure()
            for i, (fname, m, _, _, _, _) in enumerate(wl_data):
                nav = fetch_nav(scheme_names[fname])
                if nav.empty:
                    continue
                cut  = nav["date"].max() - pd.Timedelta(days=cutoffs_wl[period_wl])
                filt = nav[nav["date"] >= cut].set_index("date")["nav"]
                if len(filt) < 2 or float(filt.iloc[0]) == 0:
                    continue
                normed = (filt / float(filt.iloc[0])) * 100
                fig_cmp.add_trace(go.Scatter(
                    x=normed.index, y=normed.values,
                    name=fname[:30], line=dict(color=colors_wl[i % len(colors_wl)], width=2)
                ))
            if fig_cmp.data:
                fig_cmp.add_hline(y=100, line_color=T["muted"], line_dash="dash", line_width=0.8)
                atheme(fig_cmp, f"Watchlist Normalised Returns (Base=100, {period_wl})", h=400)
                st.plotly_chart(fig_cmp, use_container_width=True)


# ══════════════════════════════════════════════════════
# ★ NEW MODULE 9 · MONTE CARLO SIMULATOR
# ══════════════════════════════════════════════════════
elif "Monte Carlo" in option:
    st.markdown('<div class="st-title">🎲 Monte Carlo Simulator — Probabilistic NAV Forecast</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="ib">Runs 1,000+ simulations using historical return statistics · '
        'Probability cones · Terminal value distribution · Risk quantification</div>',
        unsafe_allow_html=True
    )
    need_schemes()

    sel  = st.selectbox("Select Fund", sorted(scheme_names.keys()))
    code = scheme_names[sel]

    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        n_sims    = st.select_slider("Simulations", options=[200, 500, 1000, 2000, 5000], value=1000)
    with cc2:
        horizon_y = st.slider("Forecast Horizon (Years)", 1, 10, 3)
    with cc3:
        conf_level = st.slider("Confidence Level (%)", 80, 99, 95)

    with st.spinner("Fetching data & running simulations…"):
        nav = fetch_nav(code)

    if nav.empty or len(nav) < 60:
        st.markdown('<div class="wb">Need at least 60 data points.</div>', unsafe_allow_html=True)
    else:
        m = nav_metrics(nav)
        if not m:
            st.markdown('<div class="wb">Could not compute metrics.</div>', unsafe_allow_html=True)
        else:
            mu    = m["mean_daily"]
            sigma = m["std_daily"]
            S0    = m["cur"]
            days  = horizon_y * 252

            np.random.seed(42)
            shocks = np.random.normal(mu, sigma, (n_sims, days))
            paths  = S0 * np.cumprod(1 + shocks, axis=1)

            terminal = paths[:, -1]
            p_low    = (100 - conf_level) / 2
            p_high   = 100 - p_low
            ci_lo    = np.percentile(paths, p_low, axis=0)
            ci_hi    = np.percentile(paths, p_high, axis=0)
            ci_med   = np.percentile(paths, 50, axis=0)
            ci_25    = np.percentile(paths, 25, axis=0)
            ci_75    = np.percentile(paths, 75, axis=0)

            x_days   = np.arange(1, days + 1)

            # KPI row
            t_mean  = float(np.mean(terminal))
            t_med   = float(np.median(terminal))
            t_p10   = float(np.percentile(terminal, 10))
            t_p90   = float(np.percentile(terminal, 90))
            prob_up = float((terminal > S0).mean() * 100)
            exp_r   = float((t_mean / S0 - 1) * 100)

            st.markdown(f"""
            <div class="kpi-grid" style="grid-template-columns:repeat(3,1fr);">
              <div class="kpi-card">
                <div class="top-bar" style="background:{T['cyan']}"></div>
                <div class="kpi-label">Expected NAV ({horizon_y}Y)</div>
                <div class="kpi-val">₹{t_mean:.2f}</div>
                <div class="kpi-sub">Median: ₹{t_med:.2f}</div>
              </div>
              <div class="kpi-card">
                <div class="top-bar" style="background:{T['green'] if prob_up >= 50 else T['red']}"></div>
                <div class="kpi-label">Probability of Gain</div>
                <div class="kpi-val" style="color:{T['green'] if prob_up>=50 else T['red']}">
                  {prob_up:.1f}%</div>
                <div class="kpi-sub">Expected Return: {exp_r:+.2f}%</div>
              </div>
              <div class="kpi-card">
                <div class="top-bar" style="background:{T['gold']}"></div>
                <div class="kpi-label">{conf_level}% Confidence Range</div>
                <div class="kpi-val" style="font-size:1.1rem;">
                  ₹{t_p10:.1f} — ₹{t_p90:.1f}</div>
                <div class="kpi-sub">Current NAV: ₹{S0:.2f}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Fan Chart ──
            st.markdown('<div class="st-title">🌊 Probability Fan Chart</div>', unsafe_allow_html=True)
            fig_mc = go.Figure()

            # Draw a sample of paths (thin, translucent)
            sample_idx = np.random.choice(n_sims, min(80, n_sims), replace=False)
            for idx in sample_idx:
                fig_mc.add_trace(go.Scatter(
                    x=x_days, y=paths[idx],
                    mode="lines",
                    line=dict(color=_rgba(T["cyan"], 0.04), width=0.8),
                    showlegend=False,
                    hoverinfo="skip"
                ))

            # Confidence band
            fig_mc.add_trace(go.Scatter(
                x=np.concatenate([x_days, x_days[::-1]]),
                y=np.concatenate([ci_hi, ci_lo[::-1]]),
                fill="toself",
                fillcolor=_rgba(T["cyan"], 0.07),
                line=dict(color="rgba(0,0,0,0)"),
                name=f"{conf_level}% Confidence Band",
                hoverinfo="skip"
            ))

            # IQR band
            fig_mc.add_trace(go.Scatter(
                x=np.concatenate([x_days, x_days[::-1]]),
                y=np.concatenate([ci_75, ci_25[::-1]]),
                fill="toself",
                fillcolor=_rgba(T["cyan"], 0.12),
                line=dict(color="rgba(0,0,0,0)"),
                name="IQR Band (25–75%)",
                hoverinfo="skip"
            ))

            # Median path
            fig_mc.add_trace(go.Scatter(
                x=x_days, y=ci_med,
                line=dict(color=T["cyan"], width=2.5),
                name="Median Path"
            ))

            # Upper / lower bounds
            fig_mc.add_trace(go.Scatter(
                x=x_days, y=ci_hi,
                line=dict(color=T["green"], width=1.2, dash="dot"),
                name=f"P{int(p_high)}"
            ))
            fig_mc.add_trace(go.Scatter(
                x=x_days, y=ci_lo,
                line=dict(color=T["red"], width=1.2, dash="dot"),
                name=f"P{int(p_low)}"
            ))

            # Horizontal reference
            fig_mc.add_hline(y=S0, line_color=T["gold"], line_dash="dash",
                             annotation_text=f"Current ₹{S0:.2f}",
                             annotation_font_color=T["gold"])

            # Year markers
            for yr in range(1, horizon_y + 1):
                fig_mc.add_vline(x=yr * 252, line_color=T["dim"], line_dash="dot",
                                 line_width=0.8)

            atheme(fig_mc, f"Monte Carlo Fan Chart — {n_sims:,} Simulations · {horizon_y}Y Horizon",
                   h=480)
            fig_mc.update_layout(
                xaxis_title="Trading Days",
                yaxis_title="NAV (₹)",
                yaxis_tickprefix="₹"
            )
            st.plotly_chart(fig_mc, use_container_width=True)

            # ── Terminal Distribution ──
            st.markdown('<div class="st-title">📊 Terminal NAV Distribution</div>', unsafe_allow_html=True)
            td1, td2 = st.columns([2, 1])

            with td1:
                fig_dist = go.Figure()
                fig_dist.add_trace(go.Histogram(
                    x=terminal, nbinsx=80,
                    marker=dict(
                        color=[T["green"] if v > S0 else T["red"] for v in terminal],
                        line=dict(color=T["bg"], width=0.3)
                    ),
                    name="Terminal NAV"
                ))
                fig_dist.add_vline(x=S0, line_color=T["gold"], line_dash="dash",
                                   annotation_text="Current NAV",
                                   annotation_font_color=T["gold"])
                fig_dist.add_vline(x=t_mean, line_color=T["cyan"], line_dash="dot",
                                   annotation_text="Expected",
                                   annotation_font_color=T["cyan"])
                fig_dist.add_vline(x=float(np.percentile(terminal, p_low)),
                                   line_color=T["red"], line_dash="dot",
                                   annotation_text=f"P{int(p_low)}",
                                   annotation_font_color=T["red"])
                fig_dist.add_vline(x=float(np.percentile(terminal, p_high)),
                                   line_color=T["green"], line_dash="dot",
                                   annotation_text=f"P{int(p_high)}",
                                   annotation_font_color=T["green"])
                atheme(fig_dist, f"Distribution of NAV after {horizon_y} Year(s)", h=350)
                fig_dist.update_layout(xaxis_tickprefix="₹", showlegend=False)
                st.plotly_chart(fig_dist, use_container_width=True)

            with td2:
                percentiles = [5, 10, 25, 50, 75, 90, 95]
                pct_vals    = [float(np.percentile(terminal, p)) for p in percentiles]
                pct_rets    = [(v / S0 - 1) * 100 for v in pct_vals]

                st.markdown(f"""
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;
                            color:{T['muted']};letter-spacing:1.5px;margin-bottom:0.7rem;">
                  PERCENTILE TABLE
                </div>""", unsafe_allow_html=True)
                for pct, nav_v, ret_v in zip(percentiles, pct_vals, pct_rets):
                    rc = T["green"] if ret_v >= 0 else T["red"]
                    st.markdown(f"""
                    <div style="display:flex;justify-content:space-between;
                                border-bottom:1px solid {T['dim']};padding:0.45rem 0;
                                font-family:'JetBrains Mono',monospace;font-size:0.72rem;">
                      <span style="color:{T['muted']};">P{pct}</span>
                      <span style="color:{T['text']};">₹{nav_v:.2f}</span>
                      <span style="color:{rc};">{ret_v:+.1f}%</span>
                    </div>""", unsafe_allow_html=True)

                # Prob of beating benchmarks
                benchmarks = {"Beat current": S0, "Beat 10% target": S0 * (1.10 ** horizon_y),
                              "Beat 15% target": S0 * (1.15 ** horizon_y)}
                st.markdown(f"""
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;
                            color:{T['muted']};letter-spacing:1.5px;margin:1rem 0 0.5rem;">
                  PROBABILITY OF BEATING
                </div>""", unsafe_allow_html=True)
                for lbl, target in benchmarks.items():
                    prob = float((terminal > target).mean() * 100)
                    bc   = T["green"] if prob >= 50 else T["red"]
                    st.markdown(f"""
                    <div style="display:flex;justify-content:space-between;
                                border-bottom:1px solid {T['dim']};padding:0.45rem 0;
                                font-family:'JetBrains Mono',monospace;font-size:0.72rem;">
                      <span style="color:{T['muted']};font-size:0.65rem;">{lbl}</span>
                      <span style="color:{bc};font-family:'Orbitron',monospace;
                                   font-weight:700;">{prob:.1f}%</span>
                    </div>""", unsafe_allow_html=True)