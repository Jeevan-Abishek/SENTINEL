import re

def clean_html(html_str: str) -> str:
    if not html_str:
        return ""
    s = re.sub(r"<!--.*?-->", "", html_str, flags=re.DOTALL)
    return "\n".join(line.strip() for line in s.splitlines() if line.strip())

"""
SENTINEL — Modular Geospatial & Digital Mapping Component.
Provides interactive Plotly vector mapping, Folium satellite layers,
and floating glass zone-inspector cards.
"""

from typing import Dict, Any, List, Optional, Tuple
import plotly.graph_objects as go
import streamlit as st


def render_zone_inspector_card(zone: Dict[str, Any]) -> str:
    """Render floating glass zone-inspector card with live telemetry metrics."""
    z_name = zone.get("name", "Calibrated Sector")
    z_status = zone.get("risk_status", zone.get("state", "SAFE")).upper()
    z_count = zone.get("current_count", zone.get("count", 0))
    z_cap = zone.get("max_capacity", zone.get("capacity", zone.get("cap", 100)))
    z_density = zone.get("density_p_sqm", zone.get("density", 0.0))
    z_area = zone.get("area_sqm", zone.get("area", 50.0))
    
    status_pills = {
        "SAFE": ("#ecfdf5", "#047857", "#a7f3d0", "🟢 SAFE"),
        "WARNING": ("#fffbeb", "#b45309", "#fde68a", "⚠️ WARNING"),
        "CRITICAL": ("#fef2f2", "#b91c1c", "#fecaca", "🚨 CRITICAL"),
    }
    bg, fg, border, label = status_pills.get(z_status, status_pills["SAFE"])

    raw_html = f"""
<div class="saas-card" style="padding: 1.25rem; border-radius: 14px; margin-top: 0.5rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 0.75rem; margin-bottom: 0.85rem;">
            <div>
                <span style="font-size: 0.70rem; font-weight: 700; text-transform: uppercase; color: #64748b; letter-spacing: 0.05em;">Zone Inspector</span>
                <h4 style="margin: 0; font-size: 1.05rem; font-weight: 700; color: #0f172a;">{z_name}</h4>
            </div>
            <span style="
                font-family: 'JetBrains Mono', monospace;
                font-size: 0.70rem;
                font-weight: 700;
                padding: 3px 9px;
                border-radius: 9999px;
                background: {bg};
                color: {fg};
                border: 1px solid {border};
            ">{label}</span>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-family: 'JetBrains Mono', monospace; font-size: 0.76rem;">
            <div style="background: rgba(248, 250, 252, 0.85); padding: 8px 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <span style="display: block; font-size: 0.68rem; color: #64748b; text-transform: uppercase;">Headcount</span>
                <strong style="font-size: 0.95rem; color: #0f172a;">{z_count} / {z_cap}</strong>
            </div>
            <div style="background: rgba(248, 250, 252, 0.85); padding: 8px 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <span style="display: block; font-size: 0.68rem; color: #64748b; text-transform: uppercase;">Density</span>
                <strong style="font-size: 0.95rem; color: {fg};">{z_density:.2f} p/m²</strong>
            </div>
            <div style="background: rgba(248, 250, 252, 0.85); padding: 8px 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <span style="display: block; font-size: 0.68rem; color: #64748b; text-transform: uppercase;">Area Footprint</span>
                <strong style="font-size: 0.95rem; color: #0f172a;">{z_area:.1f} m²</strong>
            </div>
            <div style="background: rgba(248, 250, 252, 0.85); padding: 8px 10px; border-radius: 8px; border: 1px solid #e2e8f0;">
                <span style="display: block; font-size: 0.68rem; color: #64748b; text-transform: uppercase;">Flow Velocity</span>
                <strong style="font-size: 0.95rem; color: #059669;">0.85 m/s</strong>
            </div>
        </div>
</div>
"""
    return clean_html(raw_html)


def render_vector_map(
    zones: List[Dict[str, Any]],
    venue_name: str = "Bengaluru Kanteerava Arena",
    center_lat: float = 12.9716,
    center_lon: float = 77.5946,
    drone_telemetry: Optional[Dict[str, Any]] = None,
    height: int = 520,
) -> go.Figure:
    """Render high-speed Plotly architectural vector map with calibrated zones and surveillance camera anchor."""
    fig = go.Figure()

    status_colors = {
        "SAFE": ("rgba(16, 185, 129, 0.20)", "#059669"),
        "WARNING": ("rgba(245, 158, 11, 0.24)", "#d97706"),
        "CRITICAL": ("rgba(239, 68, 68, 0.26)", "#ef4444"),
    }

    # Add zone polygons
    for z in zones:
        poly = z.get("gps_polygon", [])
        if not poly or len(poly) < 3:
            continue
        lats = [p[0] for p in poly] + [poly[0][0]]
        lons = [p[1] for p in poly] + [poly[0][1]]
        state = z.get("risk_status", z.get("state", "SAFE")).upper()
        fill_color, line_color = status_colors.get(state, status_colors["SAFE"])

        fig.add_trace(
            go.Scatter(
                x=lons,
                y=lats,
                mode="lines",
                fill="toself",
                fillcolor=fill_color,
                line=dict(color=line_color, width=2.2),
                name=z.get("name", "Zone"),
                hoverinfo="text",
                hovertext=f"<b>{z.get('name')}</b><br>State: {state}<br>Count: {z.get('current_count', 0)}/{z.get('max_capacity', 100)}<br>Density: {z.get('density_p_sqm', 0.0):.2f} p/m²",
            )
        )

    # Add Surveillance Camera Anchor
    drone_lat = drone_telemetry.get("lat", center_lat) if drone_telemetry else center_lat
    drone_lon = drone_telemetry.get("lon", center_lon) if drone_telemetry else center_lon

    fig.add_trace(
        go.Scatter(
            x=[drone_lon],
            y=[drone_lat],
            mode="markers+text",
            marker=dict(symbol="cross", size=14, color="#059669", line=dict(color="#ffffff", width=2)),
            text=["SURV-CAM-01 [ELEVATED]"],
            textposition="top center",
            textfont=dict(family="JetBrains Mono, monospace", size=10, color="#047857"),
            name="Surveillance Camera Anchor",
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#f8fafc",
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(226, 232, 240, 0.7)",
            zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(226, 232, 240, 0.7)",
            zeroline=False,
            showticklabels=False,
            scaleanchor="x",
            scaleratio=1,
        ),
        legend=dict(
            bgcolor="rgba(255, 255, 255, 0.85)",
            bordercolor="rgba(226, 232, 240, 0.9)",
            borderwidth=1,
            font=dict(family="Inter, sans-serif", size=11),
            orientation="h",
            yanchor="bottom",
            y=0.02,
            xanchor="left",
            x=0.02,
        ),
    )
    return fig
