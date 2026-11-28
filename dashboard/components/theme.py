"""
SENTINEL — Eco-Safety Command Theme & Centralized Styling Module.
Provides enterprise-grade high-contrast light-theme styling, Google Fonts injection,
and subtly shaded crowd-safety background photography with zero wash-out veil.
"""

from typing import Optional
import base64
from pathlib import Path


def _get_bg_data_uri() -> str:
    candidates = [
        Path(__file__).parent.parent / "assets" / "crowd_overview.jpg",
        Path("dashboard/assets/crowd_overview.jpg"),
        Path("sentinel/dashboard/assets/crowd_overview.jpg"),
        Path(__file__).parent.parent / "assets" / "crowd_drone.jpg",
        Path("dashboard/assets/crowd_drone.jpg"),
        Path("sentinel/dashboard/assets/crowd_drone.jpg"),
    ]
    for p in candidates:
        if p.exists() and p.is_file():
            try:
                b = p.read_bytes()
                mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
                b64 = base64.b64encode(b).decode("ascii")
                return f"data:{mime};base64,{b64}"
            except Exception:
                continue
    return "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=2200&q=85"


def get_theme_css(shade_opacity: float = 0.10, custom_bg_url: Optional[str] = None) -> str:
    """Generate master CSS stylesheet for SENTINEL Light-Theme command center.
    
    Args:
        shade_opacity: Background photo opacity between 0.05 and 0.60 (default 0.10).
        custom_bg_url: Optional override URL for aerial background photograph.
    """
    bg_url = custom_bg_url or _get_bg_data_uri()
    clamped_opacity = max(0.05, min(0.60, float(shade_opacity)))

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {{
        --bg-base: #f8fafc;
        --text-primary: #0f172a;
        --text-secondary: #1e293b;
        --text-muted: #334155;
        --brand-emerald: #059669;
        --brand-emerald-active: #10b981;
        --state-safe: #10b981;
        --state-warning: #f59e0b;
        --state-critical: #ef4444;
        --card-bg: rgba(255, 255, 255, 0.93);
        --card-border: #cbd5e1;
        --card-shadow: 0 4px 16px rgba(15, 23, 42, 0.07);
    }}

    /* Base typography reset - Razor sharp deep slate text */
    html, body, .stApp {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: var(--bg-base) !important;
        color: #0f172a !important;
        -webkit-font-smoothing: antialiased !important;
        -moz-osx-font-smoothing: grayscale !important;
        font-feature-settings: "cv02", "cv03", "cv04", "cv11" !important;
    }}

    [data-testid="stAppViewContainer"] {{
        background: transparent !important;
    }}

        p, .stMarkdown p, div[data-testid="stMarkdownContainer"] p {{
        font-size: 15px !important;
        line-height: 1.55 !important;
        color: #1e293b !important;
        font-weight: 500 !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption,
    .stCaption p,
    small {{
        font-size: 14px !important;
        line-height: 1.50 !important;
        color: #334155 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    label, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p {{
        font-size: 14px !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    span, div {{
        color: #1e293b;
        -webkit-font-smoothing: antialiased !important;
    }}

    h1, h2, h3, h4, h5, h6, .font-display {{
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        color: #0f172a !important;
        font-weight: 800 !important;
        letter-spacing: -0.015em !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    .font-mono, .tabular-nums, code, pre, .telemetry-val, .kpi-val {{
        font-family: 'JetBrains Mono', monospace !important;
        font-variant-numeric: tabular-nums !important;
    }}

    /* Subtly Shaded Crowd-Safety Aerial Background Photography Layer (Zero-Veil) */
    [data-testid="stAppViewContainer"]::before {{
        content: "";
        position: fixed;
        inset: 0;
        z-index: 0 !important;
        pointer-events: none !important;
        background-image: url('{bg_url}');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        opacity: {clamped_opacity:.2f};
        filter: grayscale(8%) contrast(106%);
        transition: opacity 0.2s ease;
    }}

    /* Very subtle ambient light shade (replaces heavy white veil) */
    [data-testid="stAppViewContainer"]::after {{
        content: "";
        position: fixed;
        inset: 0;
        z-index: 0 !important;
        pointer-events: none !important;
        background: radial-gradient(
            1400px circle at 50% 0%,
            rgba(248, 250, 252, 0.08) 0%,
            rgba(241, 245, 249, 0.20) 100%
        );
    }}

    /* Main viewport elevated strictly above background layer */
    .main .block-container,
    [data-testid="stMain"] .block-container {{
        position: relative !important;
        z-index: 5 !important;
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 98% !important;
    }}

    /* Solid-Frosted Card Surfaces (High-Opacity Frosted White - Zero Bleed-Through) */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stVerticalBlockBorderWrapper"] > div:first-child,
    div[data-testid="stContainer"][data-border="true"],
    div[data-testid="stMetric"],
    div[data-testid="stExpander"],
    div[data-testid="stForm"],
    div[data-testid="stAlert"],
    .saas-card,
    .kpi-card,
    .telemetry-card,
    .operator-action-bar,
    .folium-glass-wrapper,
    .alert-card,
    .log-card,
    .frosted-card {{
        background: rgba(255, 255, 255, 0.94) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 14px !important;
        padding: 18px 22px !important;
        box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08) !important;
        opacity: 1 !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }}

    /* Nested bordered containers maintain clean elevation */
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(255, 255, 255, 0.98) !important;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05) !important;
        padding: 14px 18px !important;
        margin-top: 8px !important;
        margin-bottom: 8px !important;
    }}

    div[data-testid="stContainer"][data-border="true"]:hover,
    .saas-card:hover,
    .kpi-card:hover {{
        background: #ffffff !important;
        border-color: rgba(5, 150, 105, 0.55) !important;
        box-shadow: 0 6px 20px -2px rgba(15, 23, 42, 0.12), 0 0 0 1px rgba(5, 150, 105, 0.25) !important;
    }}

    /* Plotly and Folium Transparent Canvases */
    .js-plotly-plot, div[data-testid="stPlotlyChart"], iframe {{
        background: transparent !important;
        border-radius: 12px !important;
        opacity: 1 !important;
    }}

    /* Hide Streamlit default multi-page file list navigation */
    [data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    ul[data-testid="stSidebarNavItems"] {{
        display: none !important;
        height: 0px !important;
        overflow: hidden !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    /* Translucent Sidebar Rail with Clean Daylight Contrast */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {{
        background: rgba(255, 255, 255, 0.95) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border-right: 1px solid #cbd5e1 !important;
        box-shadow: 2px 0 16px rgba(15, 23, 42, 0.05) !important;
        padding-top: 1.25rem !important;
        z-index: 50 !important;
    }}

    /* Top Streamlit Header */
    header[data-testid="stHeader"] {{
        background: transparent !important;
        backdrop-filter: blur(8px) !important;
        -webkit-backdrop-filter: blur(8px) !important;
        border-bottom: 1px solid rgba(203, 213, 225, 0.6) !important;
    }}

    /* High-Contrast Action Buttons in Main Work Area */
    div.block-container div.stButton > button,
    [data-testid="stMain"] div.stButton > button {{
        background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #047857 !important;
        border-radius: 8px !important;
        padding: 0.60rem 1.25rem !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        box-shadow: 0 2px 6px rgba(5, 150, 105, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
        transition: all 0.16s ease-in-out !important;
        cursor: pointer !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        opacity: 1 !important;
        filter: none !important;
    }}

    div.block-container div.stButton > button p,
    div.block-container div.stButton > button span,
    [data-testid="stMain"] div.stButton > button p,
    [data-testid="stMain"] div.stButton > button span {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}

    div.block-container div.stButton > button:hover,
    [data-testid="stMain"] div.stButton > button:hover {{
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        box-shadow: 0 4px 14px rgba(5, 150, 105, 0.42) !important;
        transform: translateY(-1px) !important;
        color: #FFFFFF !important;
    }}

    /* Secondary / Outlined Action Buttons (Steward verification, Pause, Reset, Snapshot) */
    div.block-container div.stButton > button[key*="steward"],
    div.block-container div.stButton > button[key*="pause"],
    div.block-container div.stButton > button[key*="reset"],
    div.block-container div.stButton > button[key*="note_"],
    div.block-container div.stButton > button[key*="btn_snap"] {{
        background: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #94A3B8 !important;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08) !important;
        font-weight: 700 !important;
    }}

    div.block-container div.stButton > button[key*="steward"] p,
    div.block-container div.stButton > button[key*="steward"] span,
    div.block-container div.stButton > button[key*="pause"] p,
    div.block-container div.stButton > button[key*="pause"] span,
    div.block-container div.stButton > button[key*="reset"] p,
    div.block-container div.stButton > button[key*="reset"] span {{
        color: #0F172A !important;
        font-weight: 700 !important;
    }}

    div.block-container div.stButton > button[key*="steward"]:hover,
    div.block-container div.stButton > button[key*="pause"]:hover,
    div.block-container div.stButton > button[key*="reset"]:hover {{
        background: #F8FAFC !important;
        color: #059669 !important;
        border-color: #059669 !important;
    }}

    /* Streamlit Metric Overhaul - High Contrast Dark Slate */
    [data-testid="stMetric"] {{
        padding: 1rem 1.25rem !important;
    }}
    [data-testid="stMetricLabel"] {{
        font-size: 0.78rem !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
        color: #334155 !important;
    }}
    [data-testid="stMetricValue"] {{
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.90rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        letter-spacing: -0.02em !important;
    }}

    /* Safety Status Pills */
    .status-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 4px 10px;
        border-radius: 9999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        font-weight: 800;
        line-height: 1.2;
        letter-spacing: 0.02em;
    }}
    .status-safe {{
        background: #ecfdf5;
        color: #047857;
        border: 1px solid #86efac;
    }}
    .status-warning {{
        background: #fffbeb;
        color: #b45309;
        border: 1px solid #fde68a;
    }}
    .status-critical {{
        background: #fef2f2;
        color: #b91c1c;
        border: 1.5px solid #fca5a5;
    }}

    /* Table & Dataframe Cells */
    table, tr, td, th, div[data-testid="stDataFrame"] {{
        color: #0f172a !important;
        font-weight: 500 !important;
    }}

    /* Custom Range Sliders */
    input[type="range"] {{
        accent-color: #059669 !important;
    }}

    /* Clean Subtle Scrollbars */
    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: transparent;
    }}
    ::-webkit-scrollbar-thumb {{
        background: #cbd5e1;
        border-radius: 9999px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: #94a3b8;
    }}
    </style>
    """
