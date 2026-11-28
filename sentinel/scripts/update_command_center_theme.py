import re
import shutil
from pathlib import Path

NEW_HEADER_IMPORTS = """import sys
import os
import time
import json
import base64
from pathlib import Path
from datetime import datetime"""

OLD_HEADER_IMPORTS = """import sys
import os
import time
import json
from pathlib import Path
from datetime import datetime"""

THEME_LOGIC = '''
# ---------------------------------------------------------
# SENTINEL Crowd Safety Command Center — Master Daylight Styling System
# High-Visibility Daylight Theme (#F4F7FB / #FFFFFF / #0F172A)
# Layered over Shaded Aerial Crowd Safety Surveillance Photo
# ---------------------------------------------------------
def _get_background_photo_data_uri() -> str:
    """Load aerial crowd safety background photo as base64 data URI with fallback."""
    candidate_paths = [
        Path(__file__).parent / "assets" / "crowd_bg.jpg",
        Path(__file__).parent / "assets" / "crowd_bg.png",
        Path(__file__).parent / "assets" / "aerial_crowd_bg.svg",
        Path(__file__).resolve().parent.parent / "dashboard" / "assets" / "aerial_crowd_bg.svg",
        Path("dashboard/assets/aerial_crowd_bg.svg"),
        Path("sentinel/dashboard/assets/aerial_crowd_bg.svg"),
    ]
    for p in candidate_paths:
        if p.exists():
            try:
                raw_bytes = p.read_bytes()
                mime = "image/svg+xml" if p.suffix.lower() == ".svg" else ("image/png" if p.suffix.lower() == ".png" else "image/jpeg")
                b64 = base64.b64encode(raw_bytes).decode("ascii")
                return f"data:{mime};base64,{b64}"
            except Exception:
                continue
    return "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' fill='%23e2e8f0'/></svg>"

_BG_PHOTO_URI = _get_background_photo_data_uri()

ECO_THEME_CSS = f"""
<style>
/* 1. Canvas Background with Shaded Aerial Crowd Safety Photo & Frosted Light Overlay */
.stApp {{
    background: 
        radial-gradient(1300px circle at 50% 0%, rgba(255, 255, 255, 0.72) 0%, rgba(244, 247, 251, 0.45) 55%, rgba(220, 232, 226, 0.75) 100%),
        linear-gradient(135deg, rgba(244, 247, 251, 0.91) 0%, rgba(238, 244, 248, 0.88) 50%, rgba(232, 241, 236, 0.91) 100%),
        url("{_BG_PHOTO_URI}") center center / cover fixed no-repeat !important;
    background-attachment: fixed !important;
    color: #0F172A !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
}}

/* Base text contrast - High-clarity dark slate */
p, span, label, div {{
    color: #334155;
}}

h1, h2, h3, h4, h5, h6 {{
    color: #0F172A !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em !important;
}}

/* 2. Streamlit Header & Navigation Reset */
#MainMenu {{ display: none !important; }}
footer {{ display: none !important; }}

header[data-testid="stHeader"] {{
    background: transparent !important;
    z-index: 100 !important;
}}
header[data-testid="stHeader"] [data-testid="stToolbar"] {{
    display: none !important;
}}

/* Ensure the sidebar toggle button is styled cleanly */
button[data-testid="stExpandSidebarButton"],
button[data-testid="stSidebarCollapseButton"] {{
    visibility: visible !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    color: #059669 !important;
    background: rgba(5, 150, 105, 0.1) !important;
    border: 1px solid rgba(5, 150, 105, 0.25) !important;
    border-radius: 8px !important;
}}

.block-container,
div[data-testid="stAppViewBlockContainer"] {{
    padding-top: 1.25rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 98% !important;
}}

/* 3. Dedicated Shaded Tactical Sidebar with Daylight Command Console Styling */
section[data-testid="stSidebar"],
[data-testid="stSidebar"] {{
    display: flex !important;
    flex-direction: column !important;
    visibility: visible !important;
    background: 
        radial-gradient(600px circle at 50% 0%, rgba(16, 185, 129, 0.06), transparent 70%),
        linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(241, 245, 249, 0.97) 100%) !important;
    backdrop-filter: blur(14px) !important;
    border-right: 1px solid rgba(203, 213, 225, 0.85) !important;
    box-shadow: 4px 0 20px rgba(15, 23, 42, 0.05) !important;
    padding: 1.5rem 1rem !important;
    min-width: 280px !important;
    max-width: 320px !important;
    width: 300px !important;
    transform: none !important;
    margin-left: 0 !important;
    z-index: 99 !important;
}}

section[data-testid="stSidebar"][data-collapsed="true"],
[data-testid="stSidebar"][data-collapsed="true"] {{
    display: flex !important;
    visibility: visible !important;
    margin-left: 0 !important;
    transform: none !important;
    width: 300px !important;
}}

[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] > div {{
    background: transparent !important;
    color: #334155 !important;
}}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div {{
    color: #334155;
}}

[data-testid="stSidebar"] hr {{
    border-color: rgba(203, 213, 225, 0.8) !important;
    margin: 1rem 0 !important;
}}

/* 4. Command Navigation Buttons with Tactical Depth */
[data-testid="stSidebar"] div.stButton {{
    margin-bottom: 6px !important;
    width: 100% !important;
}}

[data-testid="stSidebar"] div.stButton > button {{
    width: 100% !important;
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    padding: 0.65rem 1rem !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    border-radius: 8px !important;
    transition: all 0.16s ease-in-out !important;
    border: 1px solid transparent !important;
    letter-spacing: 0.01em !important;
}}

/* Inactive Sidebar Buttons: Frosted daylight pill */
[data-testid="stSidebar"] div.stButton > button[kind="secondary"],
[data-testid="stSidebar"] div.stButton > button:not([kind="primary"]) {{
    background: rgba(255, 255, 255, 0.85) !important;
    color: #334155 !important;
    border: 1px solid rgba(203, 213, 225, 0.8) !important;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04) !important;
}}

[data-testid="stSidebar"] div.stButton > button[kind="secondary"] p,
[data-testid="stSidebar"] div.stButton > button:not([kind="primary"]) p,
[data-testid="stSidebar"] div.stButton > button[kind="secondary"] span,
[data-testid="stSidebar"] div.stButton > button:not([kind="primary"]) span {{
    color: #334155 !important;
}}

[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover,
[data-testid="stSidebar"] div.stButton > button:not([kind="primary"]):hover {{
    background: rgba(236, 253, 245, 0.95) !important;
    color: #047857 !important;
    border-color: #34D399 !important;
    transform: translateX(3px) !important;
    box-shadow: 0 2px 8px rgba(16, 185, 129, 0.12) !important;
}}

[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover p,
[data-testid="stSidebar"] div.stButton > button:not([kind="primary"]):hover p {{
    color: #047857 !important;
}}

/* Active Sidebar Button: Safety Emerald Radial Glow */
[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid #059669 !important;
    box-shadow: 0 4px 12px rgba(5, 150, 105, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
    transform: none !important;
}}

[data-testid="stSidebar"] div.stButton > button[kind="primary"] p,
[data-testid="stSidebar"] div.stButton > button[kind="primary"] span {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}

/* 5. Sleek Compact Command Center Header Bar */
.sentinel-compact-header {{
    background: 
        radial-gradient(800px circle at 0% 0%, rgba(16, 185, 129, 0.08), transparent 70%),
        linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.97) 100%) !important;
    backdrop-filter: blur(12px) !important;
    color: #0F172A !important;
    padding: 1.15rem 1.6rem !important;
    border-radius: 12px !important;
    margin-bottom: 1.25rem !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
    border: 1px solid rgba(203, 213, 225, 0.85) !important;
    border-left: 5px solid #059669 !important;
    flex-wrap: wrap !important;
    gap: 12px !important;
}}

.header-left {{
    display: flex !important;
    flex-direction: column !important;
    gap: 2px !important;
}}

.header-title {{
    color: #0F172A !important;
    margin: 0 !important;
    font-size: 1.35rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.01em !important;
}}

.header-subtitle {{
    color: #475569 !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
}}

.header-right {{
    display: flex !important;
    align-items: center !important;
}}

/* 6. High-Accuracy Data KPI Cards (Frosted Glass Depth with Daylight Accents) */
.kpi-card {{
    background: 
        radial-gradient(280px circle at 90% 10%, rgba(16, 185, 129, 0.06), transparent 70%),
        rgba(255, 255, 255, 0.92) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(226, 232, 240, 0.9) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    min-height: 125px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
}}

.kpi-card:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.09), inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
    border-color: rgba(5, 150, 105, 0.4) !important;
}}

.kpi-header {{
    display: flex !important;
    justify-content: space-between !important;
    align-items: flex-start !important;
    gap: 6px !important;
    margin-bottom: 4px !important;
}}

.kpi-label, .kpi-title {{
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    color: #475569 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    line-height: 1.25 !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
    white-space: normal !important;
}}

.kpi-conf-badge {{
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    padding: 2px 7px !important;
    border-radius: 6px !important;
    letter-spacing: 0.02em !important;
    white-space: nowrap !important;
    flex-shrink: 0 !important;
    background: #DCFCE7 !important;
    color: #166534 !important;
    border: 1px solid #86EFAC !important;
}}

.kpi-val-container {{
    margin: 4px 0 !important;
}}

.kpi-val, .kpi-value {{
    font-size: 1.95rem !important;
    font-weight: 800 !important;
    color: #0F172A !important;
    line-height: 1.1 !important;
    white-space: nowrap !important;
}}

.kpi-footer {{
    display: flex !important;
    align-items: center !important;
    font-size: 0.76rem !important;
    color: #64748B !important;
}}

.kpi-pill {{
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    padding: 3px 8px !important;
    border-radius: 10px !important;
    letter-spacing: 0.02em !important;
    white-space: nowrap !important;
    background: #DCFCE7 !important;
    color: #166534 !important;
}}

/* Warning / Critical KPI Badges in Daylight Theme */
.kpi-conf-badge[style*="#FFF3E0"],
.kpi-conf-badge[style*="#E65100"] {{
    background: #FEF3C7 !important;
    color: #92400E !important;
    border: 1px solid #FCD34D !important;
}}

.kpi-conf-badge[style*="#FFEBEE"],
.kpi-conf-badge[style*="#C62828"] {{
    background: #FEE2E2 !important;
    color: #991B1B !important;
    border: 1.5px solid #FCA5A5 !important;
}}

.kpi-pill[style*="#FFF3E0"],
.kpi-pill[style*="#E65100"] {{
    background: #FEF3C7 !important;
    color: #92400E !important;
}}

.kpi-pill[style*="#FFEBEE"],
.kpi-pill[style*="#C62828"] {{
    background: #FEE2E2 !important;
    color: #991B1B !important;
}}

/* 7. Safety Status Semantics & Radiant High-Contrast Indicators */
.status-pill {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    padding: 4px 12px !important;
    border-radius: 20px !important;
    font-weight: 700 !important;
    font-size: 0.76rem !important;
    letter-spacing: 0.04em !important;
    white-space: nowrap !important;
    text-transform: uppercase !important;
}}

.status-safe {{
    background: #DCFCE7 !important;
    color: #166534 !important;
    border: 1px solid #86EFAC !important;
    box-shadow: 0 1px 3px rgba(22, 101, 52, 0.12) !important;
}}

.status-warning {{
    background: #FEF3C7 !important;
    color: #92400E !important;
    border: 1px solid #FCD34D !important;
    box-shadow: 0 1px 3px rgba(146, 64, 14, 0.12) !important;
}}

@keyframes alert-pulse {{
    0% {{
        box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5);
        border-color: #EF4444;
    }}
    70% {{
        box-shadow: 0 0 0 8px rgba(239, 68, 68, 0);
        border-color: #F87171;
    }}
    100% {{
        box-shadow: 0 0 0 0 rgba(239, 68, 68, 0);
        border-color: #EF4444;
    }}
}}

.status-critical {{
    background: #FEE2E2 !important;
    color: #991B1B !important;
    border: 1.5px solid #EF4444 !important;
    animation: alert-pulse 1.8s infinite ease-in-out !important;
}}

/* 8. Proper Tactile Action Buttons in Main Work Area */
div.block-container div.stButton > button,
[data-testid="stMain"] div.stButton > button {{
    border-radius: 8px !important;
    padding: 0.55rem 1.15rem !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid #059669 !important;
    box-shadow: 0 2px 6px rgba(5, 150, 105, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
    transition: all 0.18s ease-in-out !important;
    cursor: pointer !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
}}

div.block-container div.stButton > button:hover,
[data-testid="stMain"] div.stButton > button:hover {{
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    filter: brightness(1.05) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(5, 150, 105, 0.35) !important;
    color: #FFFFFF !important;
}}

div.block-container div.stButton > button:active,
[data-testid="stMain"] div.stButton > button:active {{
    transform: translateY(0px) !important;
    box-shadow: 0 1px 3px rgba(5, 150, 105, 0.2) !important;
}}

/* Outlined Secondary Button Variant (Pause / Reset / Note / Snap) */
div.block-container div.stButton > button[key*="pause"],
div.block-container div.stButton > button[key*="reset"],
div.block-container div.stButton > button[key*="note_"],
div.block-container div.stButton > button[key*="btn_snap"] {{
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05) !important;
}}

div.block-container div.stButton > button[key*="pause"]:hover,
div.block-container div.stButton > button[key*="reset"]:hover,
div.block-container div.stButton > button[key*="note_"]:hover,
div.block-container div.stButton > button[key*="btn_snap"]:hover {{
    background: #F1F5F9 !important;
    color: #059669 !important;
    border-color: #059669 !important;
}}

/* 9. Human-in-the-Loop Operator Alert Action Bar */
.operator-action-bar {{
    background: 
        radial-gradient(600px circle at 0% 0%, rgba(245, 158, 11, 0.12), transparent 70%),
        linear-gradient(135deg, rgba(254, 243, 199, 0.95) 0%, rgba(255, 251, 235, 0.98) 100%) !important;
    border: 1.5px solid #F59E0B !important;
    border-left: 6px solid #D97706 !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    margin-bottom: 20px !important;
    box-shadow: 0 4px 16px rgba(217, 119, 6, 0.12), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
}}

.operator-action-bar.critical {{
    background: 
        radial-gradient(600px circle at 0% 0%, rgba(239, 68, 68, 0.12), transparent 70%),
        linear-gradient(135deg, rgba(254, 226, 226, 0.95) 0%, rgba(255, 241, 242, 0.98) 100%) !important;
    border: 1.5px solid #EF4444 !important;
    border-left: 6px solid #DC2626 !important;
    box-shadow: 0 4px 16px rgba(220, 38, 38, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
}}

.operator-title {{
    font-size: 0.95rem !important;
    font-weight: 800 !important;
    color: #92400E !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
}}

.operator-action-bar.critical .operator-title {{
    color: #991B1B !important;
}}

.operator-desc {{
    font-size: 0.85rem !important;
    color: #78350F !important;
    margin-top: 3px !important;
    line-height: 1.4 !important;
}}

.operator-action-bar.critical .operator-desc {{
    color: #7F1D1D !important;
}}

/* 10. Shaded Card Containers for Plotly Charts & Content */
div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: 
        radial-gradient(400px circle at 95% 5%, rgba(16, 185, 129, 0.04), transparent 70%),
        rgba(255, 255, 255, 0.90) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(226, 232, 240, 0.85) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
    margin-bottom: 14px !important;
}}

/* 11. Telemetry Card Containers */
.telemetry-card {{
    background: 
        radial-gradient(350px circle at 90% 10%, rgba(16, 185, 129, 0.04), transparent 70%),
        rgba(255, 255, 255, 0.92) !important;
    border: 1px solid rgba(226, 232, 240, 0.9) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
}}

.telemetry-grid {{
    display: flex !important;
    flex-direction: column !important;
    gap: 10px !important;
}}

.telemetry-item {{
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    padding: 9px 12px !important;
    background: rgba(248, 250, 252, 0.95) !important;
    border: 1px solid rgba(226, 232, 240, 0.8) !important;
    border-radius: 8px !important;
}}

.telemetry-label {{
    font-size: 0.80rem !important;
    font-weight: 700 !important;
    color: #475569 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    white-space: nowrap !important;
}}

.telemetry-val {{
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: #0F172A !important;
    white-space: nowrap !important;
}}

.telemetry-delta {{
    font-size: 0.74rem !important;
    font-weight: 600 !important;
    color: #166534 !important;
    background: #DCFCE7 !important;
    border: 1px solid #86EFAC !important;
    padding: 2px 8px !important;
    border-radius: 10px !important;
    white-space: nowrap !important;
}}

/* 12. Control Toolbar Container */
.control-toolbar {{
    background: 
        radial-gradient(350px circle at 90% 10%, rgba(16, 185, 129, 0.04), transparent 70%),
        rgba(255, 255, 255, 0.92) !important;
    border: 1px solid rgba(226, 232, 240, 0.9) !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
    margin-top: 10px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.8) !important;
}}

.toolbar-header {{
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    margin-bottom: 8px !important;
}}

.toolbar-title {{
    font-size: 0.82rem !important;
    font-weight: 700 !important;
    color: #0F172A !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}}

/* 13. Eco Badge Card in Sidebar */
.eco-badge-card {{
    background: 
        radial-gradient(200px circle at 90% 10%, rgba(16, 185, 129, 0.12), transparent 70%),
        linear-gradient(135deg, rgba(236, 253, 245, 0.95) 0%, rgba(240, 253, 250, 0.95) 100%) !important;
    border: 1px solid rgba(52, 211, 153, 0.4) !important;
    border-radius: 10px !important;
    padding: 14px !important;
    margin-top: 18px !important;
    margin-bottom: 18px !important;
    box-shadow: 0 2px 8px rgba(16, 185, 129, 0.08) !important;
}}

.eco-badge-title {{
    color: #047857 !important;
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
    margin-bottom: 8px !important;
}}

.eco-row {{
    display: flex !important;
    justify-content: space-between !important;
    font-size: 0.76rem !important;
    color: #334155 !important;
    padding: 3px 0 !important;
    border-bottom: 1px solid rgba(16, 185, 129, 0.12) !important;
}}

.eco-row:last-child {{
    border-bottom: none !important;
}}

.eco-val {{
    font-weight: 600 !important;
    color: #0F172A !important;
}}

/* 14. Native Streamlit Form & Input Controls in Daylight Command Center */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"] > input,
div[data-baseweb="base-input"] > textarea {{
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
    border-radius: 8px !important;
}}

div[data-baseweb="input"]:focus-within > div,
div[data-baseweb="select"]:focus-within > div {{
    border-color: #059669 !important;
    box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.15) !important;
}}

ul[data-testid="stSelectboxVirtualDropdown"],
div[data-baseweb="popover"] div {{
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.1) !important;
}}

li[data-baseweb="menu-item"]:hover {{
    background-color: rgba(5, 150, 105, 0.1) !important;
    color: #047857 !important;
}}

div[data-testid="stSlider"] div[role="slider"] {{
    background-color: #059669 !important;
    border: 2px solid #34D399 !important;
    box-shadow: 0 0 6px rgba(5, 150, 105, 0.3) !important;
}}

div[data-testid="stCheckbox"] label span {{
    color: #1E293B !important;
}}

button[data-baseweb="tab"] {{
    color: #64748B !important;
    font-weight: 600 !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: #059669 !important;
    border-bottom-color: #059669 !important;
}}

div[data-testid="stMetric"] {{
    background: rgba(255, 255, 255, 0.9) !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 12px !important;
}}

div[data-testid="stMetricValue"] {{
    color: #0F172A !important;
}}

div[data-testid="stMetricLabel"] {{
    color: #475569 !important;
}}

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {{
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    background: #FFFFFF !important;
}}
</style>
"""'''

def update_app_py(path_str):
    p = Path(path_str)
    content = p.read_text(encoding="utf-8")

    # 1. Update imports
    if "import base64" not in content:
        content = content.replace(OLD_HEADER_IMPORTS, NEW_HEADER_IMPORTS)

    # 2. Update ECO_THEME_CSS
    # Find start and end of ECO_THEME_CSS
    start_idx = content.find("# ---------------------------------------------------------\n# SENTINEL Crowd Safety Command Center — Master Styling System")
    if start_idx == -1:
        start_idx = content.find("ECO_THEME_CSS = \"\"\"")
    end_marker = 'st.markdown(ECO_THEME_CSS, unsafe_allow_html=True)'
    end_idx = content.find(end_marker)

    if start_idx != -1 and end_idx != -1:
        # replace between start_idx and end_idx
        content = content[:start_idx] + THEME_LOGIC.strip() + "\n\n" + content[end_idx:]
    else:
        print("Warning: Could not locate ECO_THEME_CSS boundaries in", path_str)

    # 3. Update Plotly charts layout
    content = content.replace('plot_bgcolor="rgba(11, 17, 23, 0.45)"', 'plot_bgcolor="rgba(248, 250, 252, 0.75)"')
    content = content.replace('font=dict(color="#E2E8F0")', 'font=dict(color="#1E293B")')
    content = content.replace('font=dict(size=11, color="#CBD5E1")', 'font=dict(size=11, color="#334155")')

    p.write_text(content, encoding="utf-8")
    print("Successfully updated app.py at", path_str)

def update_digital_map_py(path_str):
    p = Path(path_str)
    content = p.read_text(encoding="utf-8")

    # Plotly map vector layout
    content = content.replace('plot_bgcolor="#0b1117"', 'plot_bgcolor="#F8FAFC"')
    content = content.replace('font=dict(color="#E2E8F0", family="system-ui, sans-serif")', 'font=dict(color="#0F172A", family="system-ui, sans-serif")')
    content = content.replace('bgcolor="rgba(19, 28, 38, 0.85)"', 'bgcolor="rgba(255, 255, 255, 0.95)"')
    content = content.replace('bordercolor="rgba(255, 255, 255, 0.1)"', 'bordercolor="rgba(203, 213, 225, 0.8)"')
    content = content.replace('gridcolor="rgba(255, 255, 255, 0.08)"', 'gridcolor="rgba(203, 213, 225, 0.5)"')

    # Telemetry banner
    old_banner = '<div style="background: linear-gradient(135deg, rgba(16, 27, 38, 0.95) 0%, rgba(13, 22, 32, 0.95) 100%); border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 8px;\n                        padding: 8px 14px; font-size: 0.85rem; color: #E2E8F0; display: flex;\n                        justify-content: space-between; align-items: center; flex-wrap: wrap; box-shadow: 0 4px 16px rgba(0,0,0,0.35);">'
    new_banner = '<div style="background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(248, 250, 252, 0.95) 100%); border: 1px solid rgba(5, 150, 105, 0.3); border-radius: 8px;\n                        padding: 8px 14px; font-size: 0.85rem; color: #0F172A; display: flex;\n                        justify-content: space-between; align-items: center; flex-wrap: wrap; box-shadow: 0 2px 10px rgba(15,23,42,0.06);">'
    content = content.replace(old_banner, new_banner)
    content = content.replace('<span style="color: #34D399; font-weight: 700;">FIXED (19 Sats)</span>', '<span style="color: #059669; font-weight: 700;">FIXED (19 Sats)</span>')

    # Section Headers
    content = content.replace('color: #F8FAFC; font-weight: 700; font-size: 1.10rem;', 'color: #0F172A; font-weight: 700; font-size: 1.10rem;')

    # Zone item card
    old_card = '<div style="border-left: 3px solid {border_c}; padding: 8px 12px; margin-bottom: 8px; background: rgba(19, 28, 38, 0.7); border-radius: 6px; border-top: 1px solid rgba(255,255,255,0.06); border-right: 1px solid rgba(255,255,255,0.06); border-bottom: 1px solid rgba(255,255,255,0.06);">'
    new_card = '<div style="border-left: 3px solid {border_c}; padding: 8px 12px; margin-bottom: 8px; background: rgba(255, 255, 255, 0.92); border-radius: 6px; border: 1px solid rgba(226, 232, 240, 0.9); box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);">'
    content = content.replace(old_card, new_card)
    content = content.replace('<span style="font-weight: 700; font-size: 0.88rem; color: #F8FAFC;">{z[\'name\']}</span>', '<span style="font-weight: 700; font-size: 0.88rem; color: #0F172A;">{z[\'name\']}</span>')
    content = content.replace('<div style="font-size: 0.80rem; color: #94A3B8; margin-top: 2px;">', '<div style="font-size: 0.80rem; color: #475569; margin-top: 2px;">')

    p.write_text(content, encoding="utf-8")
    print("Successfully updated digital_map.py at", path_str)

def update_zone_management_py(path_str):
    p = Path(path_str)
    content = p.read_text(encoding="utf-8")

    # Section headers
    content = content.replace('color: #F8FAFC; font-weight: 700; font-size: 1.15rem;', 'color: #0F172A; font-weight: 700; font-size: 1.15rem;')
    content = content.replace('<span style="font-size: 1.1rem; color: #94A3B8;">m²', '<span style="font-size: 1.1rem; color: #475569;">m²')

    # Density meter banner
    old_meter = '<div style="background: rgba(19, 28, 38, 0.85); border-left: 4px solid {meter_color}; border: 1px solid rgba(255,255,255,0.08); padding: 8px 12px; border-radius: 6px; font-size: 0.85rem; margin-top: 6px; color: #E2E8F0;">'
    new_meter = '<div style="background: rgba(255, 255, 255, 0.92); border-left: 4px solid {meter_color}; border: 1px solid rgba(226, 232, 240, 0.9); padding: 8px 12px; border-radius: 6px; font-size: 0.85rem; margin-top: 6px; color: #0F172A; box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);">'
    content = content.replace(old_meter, new_meter)

    # Active zone card
    old_zm_card = '<div style="border-left: 4px solid {meta[\'color\']}; border-radius: 8px; padding: 10px 14px; margin-bottom: 10px; background: rgba(19, 28, 38, 0.75); border-top: 1px solid rgba(255,255,255,0.08); border-right: 1px solid rgba(255,255,255,0.08); border-bottom: 1px solid rgba(255,255,255,0.08);">'
    new_zm_card = '<div style="border-left: 4px solid {meta[\'color\']}; border-radius: 8px; padding: 10px 14px; margin-bottom: 10px; background: rgba(255, 255, 255, 0.92); border: 1px solid rgba(226, 232, 240, 0.9); box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);">'
    content = content.replace(old_zm_card, new_zm_card)
    content = content.replace('<span style="font-weight: 700; color: #F8FAFC; font-size: 0.95rem;">{z[\'name\']}</span>', '<span style="font-weight: 700; color: #0F172A; font-size: 0.95rem;">{z[\'name\']}</span>')
    content = content.replace('<div style="font-size: 0.83rem; color: #94A3B8; line-height: 1.5;">', '<div style="font-size: 0.83rem; color: #475569; line-height: 1.5;">')

    p.write_text(content, encoding="utf-8")
    print("Successfully updated zone_management.py at", path_str)

if __name__ == "__main__":
    update_app_py("sentinel/dashboard/app.py")
    update_app_py("dashboard/app.py")
    update_digital_map_py("sentinel/dashboard/pages/digital_map.py")
    update_digital_map_py("dashboard/pages/digital_map.py")
    update_zone_management_py("sentinel/dashboard/pages/zone_management.py")
    update_zone_management_py("dashboard/pages/zone_management.py")
    print("All dashboard files successfully updated!")
