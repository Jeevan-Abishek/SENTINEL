import base64
import re
from pathlib import Path

print("=== APPLYING HERO PHOTO VISIBILITY & TYPOGRAPHY CONTRAST UPGRADES ===")

# 1. Update dashboard/components/widgets.py & sentinel/dashboard/components/widgets.py
widgets_code = '''"""
SENTINEL — Modular Dashboard Widgets & Editorial Hero Banners.
Provides high-craft reusable components: Editorial Split-View Banners,
Semantic Metric Cards with Sparklines, HITL Verification Banners, and Cryptographic Audit Cards.
"""

import base64
import hashlib
import re
import time
from pathlib import Path
from typing import Optional, List, Dict, Any


def get_base64_image(image_path_or_name: str) -> str:
    """Load local crowd photo asset and return as base64 data URI."""
    if not image_path_or_name:
        image_path_or_name = "crowd_overview.jpg"
    
    # If already a data URI or external URL, return directly
    if image_path_or_name.startswith("data:image/") or image_path_or_name.startswith("http"):
        return image_path_or_name

    candidates = [
        Path(image_path_or_name),
        Path(__file__).parent.parent / "assets" / image_path_or_name,
        Path("dashboard/assets") / image_path_or_name,
        Path("sentinel/dashboard/assets") / image_path_or_name,
        Path(__file__).parent.parent / "assets" / "crowd_overview.jpg",
        Path("dashboard/assets/crowd_overview.jpg"),
        Path("sentinel/dashboard/assets/crowd_overview.jpg"),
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

    return "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1600&q=90"


def clean_html(html_str: str) -> str:
    """Remove HTML comments and strip leading indentation from all lines.
    
    Guarantees every line begins at column 0 so CommonMark NEVER parses lines
    as indented <pre><code> blocks in Streamlit st.markdown(..., unsafe_allow_html=True).
    """
    if not html_str:
        return ""
    # Strip HTML comments
    s = re.sub(r"<!--.*?-->", "", html_str, flags=re.DOTALL)
    # Strip leading and trailing whitespace from each line, filtering empty lines
    return "\\n".join(line.strip() for line in s.splitlines() if line.strip())


def render_page_hero(
    badge: str,
    title: str,
    subtitle: str,
    status_text: str = "LIVE CV PIPELINE ACTIVE",
    status_type: str = "safe",
    image_url: Optional[str] = None,
) -> str:
    """Render high-craft editorial split-view hero banner.
    
    Layout: 52% Frosted Glass Left Panel + 45% Unclipped Shaded Crowd Photo on Right
    with clean, subtle left-edge blend only and bottom telemetry pill.
    Guaranteed zero indented code-block leaks.
    """
    selected_img = image_url or "crowd_overview.jpg"
    img_data_uri = get_base64_image(selected_img)
    
    badge_colors = {
        "safe": ("#ecfdf5", "#047857", "#86efac", "🟢"),
        "warning": ("#fffbeb", "#b45309", "#fde68a", "⚠️"),
        "critical": ("#fef2f2", "#b91c1c", "#fca5a5", "🚨"),
        "info": ("#eff6ff", "#1d4ed8", "#bfdbfe", "ℹ️"),
    }
    bg, fg, border, icon = badge_colors.get(status_type.lower(), badge_colors["safe"])

    raw_html = f"""
<div style="position: relative; overflow: hidden; display: flex; flex-direction: row; flex-wrap: wrap; width: 100%; margin-bottom: 1.25rem; background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(14px) saturate(160%); -webkit-backdrop-filter: blur(14px) saturate(160%); border: 1px solid #cbd5e1; border-radius: 16px; box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.08);">
<div style="flex: 1 1 52%; padding: 1.5rem 1.85rem; display: flex; flex-direction: column; justify-content: space-between; min-width: 280px; z-index: 2;">
<div>
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 0.5rem;">
<span style="display: inline-block; padding: 4px 11px; border-radius: 9999px; font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; background: #ecfdf5; color: #047857; border: 1.5px solid #86efac;">{badge}</span>
<span style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; font-weight: 700; color: #334155;">Ground Scale: 0.042 m/px</span>
</div>
<h1 style="margin: 0; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.50rem; font-weight: 800; color: #0f172a; letter-spacing: -0.02em; line-height: 1.25; -webkit-font-smoothing: antialiased;">{title}</h1>
<p style="margin: 0.45rem 0 0 0; font-size: 0.88rem; font-weight: 500; color: #1e293b; line-height: 1.5; max-width: 650px; -webkit-font-smoothing: antialiased;">{subtitle}</p>
</div>
<div style="margin-top: 1.15rem; display: flex; align-items: center; gap: 10px;">
<span style="display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 8px; font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; font-weight: 800; background: {bg}; color: {fg}; border: 1.5px solid {border}; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
<span>{icon}</span> {status_text}
</span>
</div>
</div>
<div style="flex: 1 1 45%; min-height: 195px; position: relative; background-image: url('{img_data_uri}'); background-size: cover; background-position: center; border-top-right-radius: 15px; border-bottom-right-radius: 15px; overflow: hidden; display: flex; align-items: flex-end; justify-content: flex-end; padding: 1.15rem;">
<div style="position: absolute; inset: 0; background: linear-gradient(90deg, #ffffff 0%, rgba(255,255,255,0.35) 22%, rgba(15,23,42,0.22) 100%), linear-gradient(0deg, rgba(15,23,42,0.55) 0%, transparent 45%); pointer-events: none;"></div>
<div style="position: relative; z-index: 2; padding: 5px 12px; border-radius: 7px; background: rgba(15, 23, 42, 0.86); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.30); font-family: 'JetBrains Mono', monospace; font-size: 0.70rem; font-weight: 800; color: #a7f3d0; display: flex; align-items: center; gap: 6px; box-shadow: 0 2px 10px rgba(0,0,0,0.40);">
<span style="display:inline-block; width:7px; height:7px; border-radius:50%; background:#10b981; box-shadow: 0 0 6px #10b981;"></span>
<span>SECTOR A–D • CALIBRATED TOPOLOGY</span>
</div>
</div>
</div>
"""
    return clean_html(raw_html)


def render_header_bar(
    title: str,
    subtitle: str,
    badge_text: str = "🟢 LIVE CV PIPELINE ACTIVE",
    badge_type: str = "safe",
) -> str:
    """Compact fallback header bar maintaining 100% backward compatibility."""
    return render_page_hero(
        badge="Command Module",
        title=title,
        subtitle=subtitle,
        status_text=badge_text,
        status_type=badge_type,
    )


def render_kpi_card(
    title: str,
    value: str,
    delta: str = "",
    state: str = "safe",
    confidence: str = "Calibrated ±2%",
    sparkline_points: Optional[List[float]] = None,
) -> str:
    """Render executive KPI metric card with semantic top accent bar and inline SVG sparkline."""
    state_accents = {
        "safe": ("#10b981", "#ecfdf5", "#047857"),
        "warning": ("#f59e0b", "#fffbeb", "#b45309"),
        "critical": ("#ef4444", "#fef2f2", "#b91c1c"),
        "neutral": ("#64748b", "#f1f5f9", "#334155"),
    }
    top_bar, pill_bg, pill_fg = state_accents.get(state.lower(), state_accents["safe"])

    points = sparkline_points or [12, 14, 18, 16, 22, 28]
    min_p = min(points) if points else 0
    max_p = max(points) if points and max(points) > min_p else 1
    w, h = 80, 26
    svg_pts = []
    step = w / max(len(points) - 1, 1)
    for i, p in enumerate(points):
        x = i * step
        y = h - ((p - min_p) / (max_p - min_p or 1) * (h - 8) + 4)
        svg_pts.append(f"{x:.1f},{y:.1f}")
    path_d = "M " + " L ".join(svg_pts)
    last_pt = svg_pts[-1].split(",") if svg_pts else ["78", "12"]

    sparkline_svg = f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow: visible;"><path d="{path_d}" fill="none" stroke="{top_bar}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{last_pt[0]}" cy="{last_pt[1]}" r="3" fill="{top_bar}"/></svg>'

    raw_html = f"""
<div style="background: rgba(255, 255, 255, 0.93); backdrop-filter: blur(14px) saturate(160%); border: 1px solid #cbd5e1; border-top: 4px solid {top_bar}; border-radius: 14px; padding: 1.15rem 1.25rem; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.07); display: flex; flex-direction: column; justify-content: space-between; min-height: 140px;">
<div style="display: flex; justify-content: space-between; align-items: center;">
<span style="font-size: 0.78rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: #334155;">{title}</span>
<span style="font-family: 'JetBrains Mono', monospace; font-size: 0.70rem; font-weight: 700; padding: 2px 7px; border-radius: 6px; background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1;">{confidence}</span>
</div>
<div style="display: flex; align-items: baseline; justify-content: space-between; margin: 0.5rem 0 0.25rem 0;">
<div style="font-family: 'JetBrains Mono', monospace; font-size: 1.90rem; font-weight: 800; color: #0f172a; letter-spacing: -0.02em;">{value}</div>
<div>{sparkline_svg}</div>
</div>
<div style="display: flex; align-items: center; justify-content: space-between; padding-top: 0.5rem; border-top: 1px solid #e2e8f0;">
<span style="display: inline-block; padding: 3px 9px; border-radius: 9999px; font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 800; background: {pill_bg}; color: {pill_fg}; border: 1px solid {top_bar}44;">{delta}</span>
<span style="font-size: 0.72rem; color: #475569; font-weight: 700; font-family: 'JetBrains Mono', monospace;">Live Vectorized</span>
</div>
</div>
"""
    return clean_html(raw_html)


def render_custom_kpi_card(
    title: str,
    value: str,
    delta: str,
    accent_color: str,
    delta_bg: str,
    delta_color: str,
    confidence_badge: str = "Calibrated ±2%",
    confidence_bg: str = "#E8F5E9",
    confidence_color: str = "#1B5E20",
) -> str:
    """Backward compatible KPI card renderer."""
    state = "critical" if "#ef4444" in accent_color.lower() or "#c62828" in accent_color.lower() else (
        "warning" if "#f59e0b" in accent_color.lower() or "#e65100" in accent_color.lower() else "safe"
    )
    return render_kpi_card(
        title=title,
        value=value,
        delta=delta,
        state=state,
        confidence=confidence_badge,
    )


def render_hitl_banner(pending_count: int, reason: str, recommended_action: str) -> str:
    """Render Human-In-The-Loop alert verification banner."""
    is_pending = pending_count > 0
    bg = "#fffbeb" if is_pending else "#ecfdf5"
    border = "#f59e0b" if is_pending else "#10b981"
    icon = "⚠️" if is_pending else "🟢"
    title = f"Human-In-The-Loop (HITL) Verification Protocol • {pending_count} PENDING" if is_pending else "HITL Protocol • ALL ACTIVE ALERTS SIGNED OFF"

    raw_html = f"""
<div style="background: {bg}; border: 1.5px solid {border}; border-left: 6px solid {border}; border-radius: 12px; padding: 1.15rem 1.35rem; margin-bottom: 1.25rem; display: flex; flex-direction: column; gap: 8px; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);">
<div style="display: flex; justify-content: space-between; align-items: center;">
<span style="font-weight: 800; font-size: 0.92rem; color: #0f172a;">{icon} {title}</span>
<span style="font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 800; padding: 3px 9px; border-radius: 6px; background: rgba(255, 255, 255, 0.9); border: 1.5px solid {border}; color: #0f172a;">MANDATORY VERIFICATION</span>
</div>
<div style="font-size: 0.85rem; color: #1e293b; font-weight: 500; line-height: 1.45;">{reason}</div>
<div style="font-size: 0.80rem; font-weight: 700; color: #047857;">Steward Guidance: {recommended_action}</div>
</div>
"""
    return clean_html(raw_html)


def render_audit_log_card(
    alert_id: str,
    zone_name: str,
    decision: str,
    operator_id: str = "OP-CHIEF-01",
    timestamp: Optional[str] = None,
    sha256_hash: Optional[str] = None,
) -> str:
    """Render cryptographic tamper-evident audit record card."""
    ts = timestamp or time.strftime("%H:%M:%S IST")
    raw_payload = f"{alert_id}|{zone_name}|{decision}|{operator_id}|{ts}"
    sim_hash = sha256_hash or hashlib.sha256(raw_payload.encode()).hexdigest()
    hash_preview = f"sha256:{sim_hash[:8]}...{sim_hash[-8:]}"

    raw_html = f"""
<div style="background: rgba(255, 255, 255, 0.94); border: 1px solid #cbd5e1; border-radius: 10px; padding: 0.80rem 1.15rem; margin-bottom: 0.5rem; display: flex; align-items: center; justify-content: space-between; gap: 12px; font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);">
<div style="display: flex; align-items: center; gap: 12px;">
<span style="color: #475569; font-weight: 600;">{ts}</span>
<span style="font-weight: 800; color: #0f172a;">{operator_id}</span>
<span style="color: #059669; font-weight: 800;">{decision}</span>
<span style="color: #1e293b; font-weight: 700;">[{zone_name}]</span>
</div>
<div style="color: #334155; font-size: 0.72rem; font-weight: 600;" title="{sim_hash}">{hash_preview}</div>
</div>
"""
    return clean_html(raw_html)


__all__ = [
    "clean_html",
    "get_base64_image",
    "render_page_hero",
    "render_header_bar",
    "render_kpi_card",
    "render_custom_kpi_card",
    "render_hitl_banner",
    "render_audit_log_card",
]
'''

for p in [Path("dashboard/components/widgets.py"), Path("sentinel/dashboard/components/widgets.py")]:
    p.write_text(widgets_code, encoding="utf-8")
    print(f"Updated widgets: {p}")

# 2. Update dashboard/components/theme.py & sentinel/dashboard/components/theme.py
theme_file = Path("dashboard/components/theme.py")
theme_code = '''"""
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

    p, span, label, div {{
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
    div[data-testid="stContainer"][data-border="true"],
    div[data-testid="stMetric"],
    .saas-card,
    .kpi-card,
    .telemetry-card,
    .operator-action-bar,
    .folium-glass-wrapper {{
        background: rgba(255, 255, 255, 0.93) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.07) !important;
        opacity: 1 !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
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
'''

for p in [Path("dashboard/components/theme.py"), Path("sentinel/dashboard/components/theme.py")]:
    p.write_text(theme_code, encoding="utf-8")
    print(f"Updated theme: {p}")

# 3. Update dashboard/components/charts.py & sentinel/dashboard/components/charts.py
for p in [Path("dashboard/components/charts.py"), Path("sentinel/dashboard/components/charts.py")]:
    content = p.read_text(encoding="utf-8")
    content = content.replace('MONO_FONT = dict(family="JetBrains Mono, monospace", color="#475569", size=11)',
                              'MONO_FONT = dict(family="JetBrains Mono, monospace", color="#0f172a", size=11)')
    content = content.replace('tickfont=dict(size=11, color="#334155")',
                              'tickfont=dict(size=11, color="#0f172a")')
    content = content.replace('tickfont=dict(size=11, color="#475569")',
                              'tickfont=dict(size=11, color="#0f172a")')
    p.write_text(content, encoding="utf-8")
    print(f"Updated charts: {p}")

# 4. Update dashboard/app.py & sentinel/dashboard/app.py render_header_bar image mappings
for p in [Path("dashboard/app.py"), Path("sentinel/dashboard/app.py")]:
    content = p.read_text(encoding="utf-8")
    old_hero_imgs = '''    hero_images = {
        "overview": "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1400&q=85",
        "monitoring": "https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?auto=format&fit=crop&w=1400&q=85",
        "map": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1400&q=85",
        "zone": "https://images.unsplash.com/photo-1524368535928-5b5e00ddc76b?auto=format&fit=crop&w=1400&q=85",
        "analytics": "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=85",
        "risk": "https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=85",
        "settings": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1400&q=85",
    }'''

    new_hero_imgs = '''    hero_images = {
        "overview": "crowd_overview.jpg",
        "monitoring": "crowd_drone.jpg",
        "map": "crowd_overview.jpg",
        "zone": "crowd_arena.jpg",
        "analytics": "crowd_transit.jpg",
        "risk": "crowd_transit.jpg",
        "settings": "crowd_drone.jpg",
    }'''

    if old_hero_imgs in content:
        content = content.replace(old_hero_imgs, new_hero_imgs)
        content = content.replace('selected_img = hero_images["overview"]', 'selected_img = "crowd_overview.jpg"')

    p.write_text(content, encoding="utf-8")
    print(f"Updated app.py hero images: {p}")

print("=== ALL UPGRADES APPLIED CLEANLY ===")
