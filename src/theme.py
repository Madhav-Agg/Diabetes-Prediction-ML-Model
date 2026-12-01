"""Shared visual system. Inject once per page after set_page_config."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st

APP_NAME = "Smart Diabetes Risk Predictor"
APP_TAGLINE = "Clinical-style risk analytics for educational use"

# Design brief (locked):
# Purpose:    Estimate diabetes risk and inspect trained models/dataset
# Audience:   Students, clinicians exploring ML, general users on laptop/phone
# Tone:       Clinical Precision — EHR workstation, not a marketing landing page
# Reference:  Hospital analytics consoles, BMJ statistical figures
# Palette:    Cool paper base, navy ink, one medical blue
# Type:       Source Serif 4 display / Source Sans 3 text
# Memorable:  Navy sidebar rail + a single ruled metric strip, not card grids
# Restraint:  No nested white cards, no gradients, no drop shadows, no emoji as UI

THEME_CSS = """
<style>
@import url("https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap");

:root {
  --font-display: "Source Serif 4", "Iowan Old Style", Palatino, "Palatino Linotype", serif;
  --font-text: "Source Sans 3", "Segoe UI", "Helvetica Neue", Arial, sans-serif;

  --step--1: 0.833rem;
  --step-0: 1rem;
  --step-1: 1.2rem;
  --step-2: 1.44rem;
  --step-3: 1.728rem;
  --step-4: 2.074rem;

  --space-3xs: 0.25rem;
  --space-2xs: 0.5rem;
  --space-xs: 0.75rem;
  --space-s: 1rem;
  --space-m: 1.5rem;
  --space-l: 2rem;
  --space-xl: 3rem;

  --base: #F4F7FB;
  --surface: #FFFFFF;
  --ink: #172B4D;
  --ink-2: #4A5D73;
  --accent: #246BCE;
  --accent-ink: #FFFFFF;
  --accent-2: #0E8A7C;
  --success: #16865B;
  --success-bg: #E6F5EE;
  --warning: #B56F10;
  --warning-bg: #FBF0DC;
  --danger: #C13B3B;
  --danger-bg: #FBEAEA;
  --info-bg: #E7F0FB;
  --line: #E3EAF2;
  --sidebar: #10243E;
  --sidebar-ink: #E8EEF6;
  --sidebar-muted: #A9B8CC;
  --radius: 6px;
}

html, body, [data-testid="stAppViewContainer"],
[data-testid="stHeader"], [data-testid="stToolbar"] {
  background: var(--base) !important;
  color: var(--ink) !important;
  font-family: var(--font-text) !important;
}

[data-testid="stHeader"] { background: var(--base) !important; }

.block-container {
  padding-top: var(--space-m) !important;
  padding-bottom: var(--space-xl) !important;
  max-width: 1120px !important;
}

h1, h2, h3, .sdrp-title {
  font-family: var(--font-display) !important;
  color: var(--ink) !important;
  letter-spacing: -0.02em;
  font-weight: 700 !important;
  line-height: 1.15 !important;
}

h1 { font-size: var(--step-3) !important; margin-bottom: var(--space-2xs) !important; }
h2 { font-size: var(--step-2) !important; margin-top: var(--space-l) !important; }
h3 { font-size: var(--step-1) !important; }

p, li, span, label, .stMarkdown, .stCaption, .stText {
  color: var(--ink);
}

.sdrp-lede {
  color: var(--ink-2) !important;
  font-size: var(--step-0);
  max-width: 62ch;
  margin: 0 0 var(--space-m) 0;
}

.sdrp-kicker {
  font-family: var(--font-text);
  font-size: var(--step--1);
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: var(--space-3xs);
}

hr, [data-testid="stMarkdownContainer"] hr {
  border: none;
  border-top: 1px solid var(--line);
  margin: var(--space-m) 0;
}

/* Sidebar: dark rail, but never force * { color: white } */
[data-testid="stSidebar"] {
  background: var(--sidebar) !important;
  border-right: 1px solid #0B1A2E;
}
[data-testid="stSidebar"] > div:first-child {
  background: var(--sidebar) !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
  color: var(--sidebar-ink) !important;
}

[data-testid="stSidebarNav"] a,
[data-testid="stSidebarNav"] a span,
[data-testid="stSidebarNav"] span {
  color: var(--sidebar-ink) !important;
}

[data-testid="stSidebarNav"] a {
  border-radius: var(--radius) !important;
  padding: 0.45rem 0.7rem !important;
}

[data-testid="stSidebarNav"] a:hover {
  background: rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stSidebarNav"] a[aria-current="page"],
[data-testid="stSidebarNav"] li[aria-current="page"] a,
[data-testid="stSidebarNav"] [aria-selected="true"] {
  background: var(--accent) !important;
  color: #FFFFFF !important;
}

[data-testid="stSidebarNav"] a[aria-current="page"] span {
  color: #FFFFFF !important;
}

.sdrp-brand {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-2xs) 0 var(--space-s);
  border-bottom: 1px solid rgba(255,255,255,0.12);
  margin-bottom: var(--space-s);
}
.sdrp-mark {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-weight: 700;
  font-size: 0.95rem;
  flex-shrink: 0;
}
.sdrp-brand-name {
  color: #FFFFFF !important;
  font-weight: 600;
  font-size: 0.95rem;
  line-height: 1.2;
}
.sdrp-brand-sub {
  color: var(--sidebar-muted) !important;
  font-size: 0.75rem;
  line-height: 1.3;
}

.sdrp-side-note {
  color: var(--sidebar-muted) !important;
  font-size: 0.75rem;
  line-height: 1.45;
  margin-top: var(--space-l);
}

/* Metrics as a ruled strip, not giant cards */
[data-testid="stMetric"] {
  background: transparent;
  border: none;
  padding: 0;
}
[data-testid="stMetricLabel"] {
  color: var(--ink-2) !important;
  font-size: var(--step--1) !important;
}
[data-testid="stMetricValue"] {
  color: var(--ink) !important;
  font-size: var(--step-2) !important;
  font-weight: 700 !important;
}
[data-testid="stMetricDelta"] { color: var(--ink-2) !important; }

div[data-testid="stMetric"] {
  border-right: 1px solid var(--line);
  padding-right: var(--space-m);
}
div[data-testid="column"]:last-child div[data-testid="stMetric"] {
  border-right: none;
}

/* Inputs — high contrast on white */
label, .stSelectbox label, .stNumberInput label, .stSlider label,
.stTextInput label, .stRadio label, .stMultiSelect label {
  color: var(--ink) !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
}

.stTextInput input, .stNumberInput input, .stTextArea textarea,
[data-baseweb="input"] input, [data-baseweb="base-input"] input {
  color: var(--ink) !important;
  background: var(--surface) !important;
  caret-color: var(--ink) !important;
}

.stTextInput input::placeholder, .stTextArea textarea::placeholder {
  color: #6B7C90 !important;
  opacity: 1 !important;
}

[data-baseweb="select"] > div,
[data-baseweb="select"] span {
  color: var(--ink) !important;
  background-color: var(--surface) !important;
}

div[data-baseweb="popover"],
div[data-baseweb="popover"] ul,
ul[role="listbox"],
li[role="option"] {
  background: #FFFFFF !important;
  color: var(--ink) !important;
}

li[role="option"]:hover,
li[role="option"][aria-selected="true"] {
  background: var(--info-bg) !important;
  color: var(--ink) !important;
}

.stMultiSelect span { color: var(--ink) !important; }

.stSlider [data-testid="stTickBarMin"],
.stSlider [data-testid="stTickBarMax"] {
  color: var(--ink-2) !important;
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  background: var(--accent) !important;
  color: #FFFFFF !important;
  border: 1px solid var(--accent) !important;
  border-radius: var(--radius) !important;
  min-height: 44px;
  font-weight: 600 !important;
  font-family: var(--font-text) !important;
  box-shadow: none !important;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
  background: #1B56A8 !important;
  color: #FFFFFF !important;
  border-color: #1B56A8 !important;
}
.stButton > button:focus-visible {
  outline: 2px solid var(--accent) !important;
  outline-offset: 2px !important;
}
.stButton > button[kind="secondary"] {
  background: #FFFFFF !important;
  color: var(--ink) !important;
  border: 1px solid var(--line) !important;
}
.stButton > button[kind="secondary"]:hover {
  background: var(--info-bg) !important;
  color: var(--ink) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
  color: var(--ink-2) !important;
  font-weight: 600;
}
.stTabs [aria-selected="true"] {
  color: var(--ink) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
  background-color: var(--accent) !important;
}

/* Expanders, alerts, dataframes */
.streamlit-expanderHeader, [data-testid="stExpander"] summary {
  color: var(--ink) !important;
}
[data-testid="stExpander"] {
  background: transparent !important;
  border: 1px solid var(--line) !important;
  border-radius: var(--radius) !important;
}

[data-testid="stAlert"] {
  color: var(--ink) !important;
  background: var(--info-bg) !important;
  border: 1px solid var(--line) !important;
}
[data-testid="stAlert"] p { color: var(--ink) !important; }

[data-testid="stDataFrame"], [data-testid="stTable"],
[data-testid="stDataFrame"] * {
  color: var(--ink) !important;
}

/* Tooltips */
div[role="tooltip"] {
  background: #10243E !important;
  color: #FFFFFF !important;
}

/* Plotly */
.js-plotly-plot .plotly .gtitle, .js-plotly-plot .plotly text {
  fill: var(--ink) !important;
}

/* Status chips */
.sdrp-chip {
  display: inline-block;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.sdrp-chip-ok { background: var(--success-bg); color: var(--success); }
.sdrp-chip-warn { background: var(--warning-bg); color: var(--warning); }
.sdrp-chip-bad { background: var(--danger-bg); color: var(--danger); }

.sdrp-callout {
  border-left: 3px solid var(--accent);
  padding: var(--space-s) var(--space-m);
  margin: var(--space-m) 0;
  background: var(--info-bg);
  color: var(--ink);
  max-width: 75ch;
}
.sdrp-callout.warn {
  border-left-color: var(--warning);
  background: var(--warning-bg);
}
.sdrp-callout.bad {
  border-left-color: var(--danger);
  background: var(--danger-bg);
}
.sdrp-callout.ok {
  border-left-color: var(--success);
  background: var(--success-bg);
}

.sdrp-result {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-s);
  padding: var(--space-m) 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}
.sdrp-result-class {
  font-family: var(--font-display);
  font-size: var(--step-3);
  color: var(--ink);
  margin: 0;
}
.sdrp-muted { color: var(--ink-2) !important; font-size: var(--step--1); }

.sdrp-section-rule {
  border-top: 1px solid var(--line);
  margin: var(--space-l) 0 var(--space-s);
}

footer { visibility: hidden; }
#MainMenu { visibility: hidden; }

@media (max-width: 768px) {
  .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
  h1 { font-size: var(--step-2) !important; }
  div[data-testid="stMetric"] { border-right: none; padding-right: 0; }
}
</style>
"""


def init_page(page_title: str, page_icon: str = "🩺") -> None:
    st.set_page_config(
        page_title=f"{page_title} · {APP_NAME}",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_chrome()


def apply_chrome() -> None:
    from src.paths import ASSETS_DIR

    logo = ASSETS_DIR / "logo.svg"
    if logo.exists() and hasattr(st, "logo"):
        st.logo(str(logo))
    st.markdown(THEME_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            """
            <div class="sdrp-brand">
              <div class="sdrp-mark">SD</div>
              <div>
                <div class="sdrp-brand-name">Smart Diabetes</div>
                <div class="sdrp-brand-sub">Risk analytics</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p class="sdrp-side-note">Educational ML tool. Not a medical diagnosis. Always consult a clinician.</p>',
            unsafe_allow_html=True,
        )
