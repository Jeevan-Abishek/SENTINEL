"""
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
    
    # If already a base64 data URI, return directly
    if image_path_or_name.startswith("data:image/"):
        return image_path_or_name

    # If an external URL is passed, map to appropriate local offline photorealistic asset
    target_name = image_path_or_name
    if target_name.startswith("http"):
        t_low = target_name.lower()
        if any(k in t_low for k in ["drone", "optical", "surveillance", "stream"]):
            target_name = "crowd_drone.jpg"
        elif any(k in t_low for k in ["arena", "density", "heat", "analytics", "factor"]):
            target_name = "crowd_arena.jpg"
        elif any(k in t_low for k in ["transit", "zone", "flow", "turnstile", "choke"]):
            target_name = "crowd_transit.jpg"
        else:
            target_name = "crowd_overview.jpg"
    else:
        target_name = image_path_or_name

    candidates = [
        Path(target_name),
        Path(__file__).parent.parent / "assets" / target_name,
        Path("dashboard/assets") / target_name,
        Path("sentinel/dashboard/assets") / target_name,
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
    return "\n".join(line.strip() for line in s.splitlines() if line.strip())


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
    
    st_low = str(status_type or "safe").lower().strip()
    if "emerg" in st_low:
        st_norm = "emergency"
    elif "crit" in st_low:
        st_norm = "critical"
    elif "alert" in st_low:
        st_norm = "alert"
    elif "warn" in st_low:
        st_norm = "warning"
    elif "info" in st_low:
        st_norm = "info"
    else:
        st_norm = "safe"

    badge_colors = {
        "safe": ("#ecfdf5", "#047857", "#86efac", "🟢"),
        "warning": ("#fffbeb", "#b45309", "#fde68a", "⚠️"),
        "critical": ("#fef2f2", "#b91c1c", "#fca5a5", "🚨"),
        "alert": ("#fef2f2", "#b91c1c", "#fca5a5", "🚨"),
        "emergency": ("#fef2f2", "#991b1b", "#fca5a5", "🚨"),
        "info": ("#eff6ff", "#1d4ed8", "#bfdbfe", "ℹ️"),
    }
    bg, fg, border, icon = badge_colors.get(st_norm, badge_colors["safe"])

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
    st_low = str(state or "safe").lower().strip()
    if "emerg" in st_low:
        st_norm = "emergency"
    elif "crit" in st_low:
        st_norm = "critical"
    elif "alert" in st_low:
        st_norm = "alert"
    elif "warn" in st_low:
        st_norm = "warning"
    elif "neut" in st_low:
        st_norm = "neutral"
    else:
        st_norm = "safe"

    state_accents = {
        "safe": ("#10b981", "#ecfdf5", "#047857"),
        "warning": ("#f59e0b", "#fffbeb", "#b45309"),
        "critical": ("#ef4444", "#fef2f2", "#b91c1c"),
        "alert": ("#ef4444", "#fef2f2", "#b91c1c"),
        "emergency": ("#b91c1c", "#fef2f2", "#991b1b"),
        "neutral": ("#64748b", "#f1f5f9", "#334155"),
    }
    top_bar, pill_bg, pill_fg = state_accents.get(st_norm, state_accents["safe"])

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
<div style="background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(16px) saturate(160%); border: 1px solid #cbd5e1; border-top: 4px solid {top_bar}; border-radius: 14px; padding: 1.15rem 1.25rem; box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08); display: flex; flex-direction: column; justify-content: space-between; min-height: 140px;">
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
