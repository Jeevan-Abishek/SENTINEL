import os
from pathlib import Path

# 1. New theme.py content
THEME_CONTENT = '''"""
SENTINEL — Eco-Safety Command Theme & Centralized Styling Module.
Provides enterprise-grade high-contrast light-theme styling, Google Fonts injection,
and subtly shaded crowd-safety background photography with zero wash-out veil.
"""

from typing import Optional
import base64
from pathlib import Path


def _get_bg_data_uri() -> str:
    candidates = [
        Path(__file__).parent.parent / "assets" / "crowd_bg.jpg",
        Path(__file__).parent.parent / "assets" / "crowd_bg.png",
        Path(__file__).parent.parent / "assets" / "aerial_crowd_bg.svg",
        Path("dashboard/assets/aerial_crowd_bg.svg"),
        Path("sentinel/dashboard/assets/aerial_crowd_bg.svg"),
    ]
    for p in candidates:
        if p.exists():
            try:
                b = p.read_bytes()
                mime = "image/svg+xml" if p.suffix.lower() == ".svg" else ("image/png" if p.suffix.lower() == ".png" else "image/jpeg")
                b64 = base64.b64encode(b).decode("ascii")
                return f"data:{mime};base64,{b64}"
            except Exception:
                continue
    return "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=2200&q=85"


def get_theme_css(shade_opacity: float = 0.28, custom_bg_url: Optional[str] = None) -> str:
    """Generate master CSS stylesheet for SENTINEL Light-Theme command center.
    
    Args:
        shade_opacity: Background photo opacity between 0.10 and 0.60 (default 0.28).
        custom_bg_url: Optional override URL for aerial background photograph.
    """
    bg_url = custom_bg_url or _get_bg_data_uri()
    clamped_opacity = max(0.10, min(0.60, float(shade_opacity)))

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {{
        --bg-base: #f8fafc;
        --text-primary: #0f172a;
        --text-secondary: #334155;
        --text-muted: #64748b;
        --brand-emerald: #059669;
        --brand-emerald-active: #10b981;
        --state-safe: #10b981;
        --state-warning: #f59e0b;
        --state-critical: #ef4444;
        --card-bg: rgba(255, 255, 255, 0.96);
        --card-border: #cbd5e1;
        --card-shadow: 0 4px 16px -2px rgba(15, 23, 42, 0.07);
    }}

    /* Base typography reset - High contrast dark slate */
    html, body, .stApp {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: var(--bg-base) !important;
        color: var(--text-primary) !important;
        font-feature-settings: "cv02", "cv03", "cv04", "cv11" !important;
    }}

    [data-testid="stAppViewContainer"] {{
        background: transparent !important;
    }}

    p, span, label, div {{
        color: var(--text-primary);
    }}

    h1, h2, h3, h4, h5, h6, .font-display {{
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        color: var(--text-primary) !important;
        font-weight: 800 !important;
        letter-spacing: -0.015em !important;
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
        background-position: center 30%;
        background-attachment: fixed;
        opacity: {clamped_opacity:.2f};
        filter: grayscale(10%) contrast(105%);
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
            rgba(248, 250, 252, 0.15) 0%,
            rgba(241, 245, 249, 0.35) 100%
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

    /* Crisp High-Contrast Cards & Metric Containers (Zero Faded/Milky Look) */
    div[data-testid="stContainer"][data-border="true"],
    div[data-testid="stMetric"],
    .saas-card,
    .kpi-card,
    .telemetry-card,
    .operator-action-bar,
    .folium-glass-wrapper {{
        background: var(--card-bg) !important;
        backdrop-filter: blur(8px) !important;
        -webkit-backdrop-filter: blur(8px) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 12px !important;
        box-shadow: var(--card-shadow) !important;
        opacity: 1 !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }}

    div[data-testid="stContainer"][data-border="true"]:hover,
    .saas-card:hover,
    .kpi-card:hover {{
        background: #ffffff !important;
        border-color: rgba(5, 150, 105, 0.5) !important;
        box-shadow: 0 6px 20px -2px rgba(15, 23, 42, 0.10), 0 0 0 1px rgba(5, 150, 105, 0.2) !important;
    }}

    /* Plotly and Folium Transparent Canvases */
    .js-plotly-plot, div[data-testid="stPlotlyChart"], iframe {{
        background: transparent !important;
        border-radius: 12px !important;
        opacity: 1 !important;
    }}

    /* Translucent Sidebar Rail with Clean Daylight Contrast */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {{
        background: rgba(255, 255, 255, 0.94) !important;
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
        box-shadow: 0 2px 6px rgba(5, 150, 105, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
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
        font-size: 0.76rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
        color: #475569 !important;
    }}
    [data-testid="stMetricValue"] {{
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.85rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        letter-spacing: -0.02em !important;
    }}

    /* Safety Status Pills */
    .status-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 9px;
        border-radius: 9999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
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
'''

# Update theme.py in both locations
for p in [Path("dashboard/components/theme.py"), Path("sentinel/dashboard/components/theme.py")]:
    p.write_text(THEME_CONTENT, encoding="utf-8")
    print(f"Updated {p}")

# 2. Update ECO_THEME_CSS in dashboard/app.py and sentinel/dashboard/app.py
for p in [Path("dashboard/app.py"), Path("sentinel/dashboard/app.py")]:
    content = p.read_text(encoding="utf-8")
    
    # Update button font-weight to 700 in action buttons
    content = content.replace("font-weight: 600 !important;\n    font-size: 0.88rem !important;\n    background: linear-gradient(135deg, #059669",
                              "font-weight: 700 !important;\n    font-size: 0.88rem !important;\n    background: linear-gradient(135deg, #059669")
    
    # Add steward key to secondary outlined buttons
    old_outlined = '''/* Outlined Secondary Button Variant (Pause / Reset / Note / Snap) */
div.block-container div.stButton > button[key*="pause"],
div.block-container div.stButton > button[key*="reset"],
div.block-container div.stButton > button[key*="note_"],
div.block-container div.stButton > button[key*="btn_snap"] {'''
    new_outlined = '''/* Outlined Secondary Button Variant (Pause / Reset / Note / Snap / Steward) */
div.block-container div.stButton > button[key*="pause"],
div.block-container div.stButton > button[key*="reset"],
div.block-container div.stButton > button[key*="note_"],
div.block-container div.stButton > button[key*="btn_snap"],
div.block-container div.stButton > button[key*="steward"] {'''
    if old_outlined in content:
        content = content.replace(old_outlined, new_outlined)

    # Add hover for steward
    old_hover = '''div.block-container div.stButton > button[key*="pause"]:hover,
div.block-container div.stButton > button[key*="reset"]:hover,
div.block-container div.stButton > button[key*="note_"]:hover,
div.block-container div.stButton > button[key*="btn_snap"]:hover {'''
    new_hover = '''div.block-container div.stButton > button[key*="pause"]:hover,
div.block-container div.stButton > button[key*="reset"]:hover,
div.block-container div.stButton > button[key*="note_"]:hover,
div.block-container div.stButton > button[key*="btn_snap"]:hover,
div.block-container div.stButton > button[key*="steward"]:hover {'''
    if old_hover in content:
        content = content.replace(old_hover, new_hover)

    # Also add text color rule for secondary outlined buttons
    sec_text_rule = '''
div.block-container div.stButton > button[key*="pause"] p,
div.block-container div.stButton > button[key*="pause"] span,
div.block-container div.stButton > button[key*="reset"] p,
div.block-container div.stButton > button[key*="reset"] span,
div.block-container div.stButton > button[key*="note_"] p,
div.block-container div.stButton > button[key*="note_"] span,
div.block-container div.stButton > button[key*="btn_snap"] p,
div.block-container div.stButton > button[key*="btn_snap"] span,
div.block-container div.stButton > button[key*="steward"] p,
div.block-container div.stButton > button[key*="steward"] span {
    color: #0F172A !important;
    font-weight: 700 !important;
}
'''
    if "div.block-container div.stButton > button[key*=\"steward\"] p" not in content:
        content = content.replace(new_hover, sec_text_rule + "\n" + new_hover)

    p.write_text(content, encoding="utf-8")
    print(f"Updated {p}")

print("Contrast enhancement applied cleanly.")
