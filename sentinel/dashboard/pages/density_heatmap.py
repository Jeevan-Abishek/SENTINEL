import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Ground-Plane Metric Density Heatmap Page.
"""
import streamlit as st
import numpy as np

try:
    from dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from dashboard.components.charts import create_density_heatmap_chart
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from sentinel.dashboard.components.charts import create_density_heatmap_chart


def render_density_heatmap_page():
    analytics_summary = st.session_state.get("latest_analytics_summary") or {}
    dens_data = analytics_summary.get("density") or {}

    peak_dens_raw = dens_data.get("max_density_p_sqm")
    if peak_dens_raw is None or not (isinstance(peak_dens_raw, (int, float)) and np.isfinite(peak_dens_raw)):
        peak_dens_raw = dens_data.get("density_p_sqm")
    if peak_dens_raw is None or not (isinstance(peak_dens_raw, (int, float)) and np.isfinite(peak_dens_raw)):
        peak_dens_raw = 2.40
    peak_dens = float(peak_dens_raw)

    avg_dens_raw = dens_data.get("avg_density")
    if avg_dens_raw is None or not (isinstance(avg_dens_raw, (int, float)) and np.isfinite(avg_dens_raw)):
        avg_dens_raw = dens_data.get("density_p_sqm")
    if avg_dens_raw is None or not (isinstance(avg_dens_raw, (int, float)) and np.isfinite(avg_dens_raw)):
        avg_dens_raw = 1.65
    avg_dens = float(avg_dens_raw)

    area_raw = dens_data.get("area_sqm")
    if area_raw is None or not (isinstance(area_raw, (int, float)) and np.isfinite(area_raw)):
        area_raw = dens_data.get("calibrated_area_sqm")
    if area_raw is None or not (isinstance(area_raw, (int, float)) and np.isfinite(area_raw)):
        area_raw = 165.0
    area_sqm = float(area_raw)

    proj_dens_raw = dens_data.get("projected_density_5m")
    if proj_dens_raw is None or not (isinstance(proj_dens_raw, (int, float)) and np.isfinite(proj_dens_raw)):
        proj_dens_raw = dens_data.get("projected_density_5min")
    if proj_dens_raw is None or not (isinstance(proj_dens_raw, (int, float)) and np.isfinite(proj_dens_raw)):
        proj_dens_raw = 2.85
    proj_dens = float(proj_dens_raw)

    status_type = "critical" if peak_dens >= 5.0 else ("warning" if peak_dens >= 3.0 else "safe")
    status_label = "CRITICAL SURGE (≥5.0)" if peak_dens >= 5.0 else ("ELEVATED (≥3.0)" if peak_dens >= 3.0 else "NORMAL FLOW (<3.0)")

    st.markdown(
        render_page_hero(
            badge="Metric Density",
            title="Ground-Plane Metric Density Heatmap",
            subtitle="Continuous 2D Gaussian Kernel Density Estimation (KDE) projected across calibrated venue metric coordinates (p/m²).",
            status_text=f"PEAK: {peak_dens:.2f} P/M² ({status_label})",
            status_type=status_type,
            image_url="crowd_arena.jpg",
        ),
        unsafe_allow_html=True,
    )

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(
            render_custom_kpi_card(
                "CURRENT PEAK DENSITY",
                f"{peak_dens:.2f} p/m²",
                status_label,
                "#C62828" if peak_dens >= 5.0 else ("#B25000" if peak_dens >= 3.0 else "#2E7D32"),
                "#FFEBEE" if peak_dens >= 5.0 else ("#FFF3E0" if peak_dens >= 3.0 else "#E8F5E9"),
                "#C62828" if peak_dens >= 5.0 else ("#B25000" if peak_dens >= 3.0 else "#2E7D32"),
                confidence_badge="🎯 Calibrated Ground-Truth",
            ),
            unsafe_allow_html=True,
        )
    with kpi2:
        st.markdown(
            render_custom_kpi_card(
                "AVERAGE DENSITY",
                f"{avg_dens:.2f} p/m²",
                "Monitored Footprint",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="📐 Spatial Mean",
            ),
            unsafe_allow_html=True,
        )
    with kpi3:
        st.markdown(
            render_custom_kpi_card(
                "CALIBRATED SURFACE",
                f"{area_sqm:.1f} m²",
                "Arena Ground-Plane",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="🗺️ Homography Aligned",
            ),
            unsafe_allow_html=True,
        )
    with kpi4:
        st.markdown(
            render_custom_kpi_card(
                "5-MIN PROJECTED PEAK",
                f"{proj_dens:.2f} p/m²",
                "Predictive Forward Trend",
                "#B25000" if proj_dens >= 3.0 else "#2E7D32",
                "#FFF3E0" if proj_dens >= 3.0 else "#E8F5E9",
                "#8A3C00" if proj_dens >= 3.0 else "#1B5E20",
                confidence_badge="⏳ Linear Trend Model",
            ),
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.subheader("Metric Density Surface & Threshold Contours")
        st.caption("2D Gaussian continuous density projection in calibrated meters. Green: safe (<3.0 p/m²), Amber: warning (3.0-4.9 p/m²), Red: critical (≥5.0 p/m²).")
        fig = create_density_heatmap_chart(height=380)
        st.plotly_chart(fig, width="stretch")

    with st.container(border=True):
        st.subheader("Crowd Safety Operational Standards (Fruin Levels of Service)")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                """
                <div style="background: #E8F5E9; border-left: 4px solid #2E7D32; padding: 12px; border-radius: 6px;">
                    <div style="font-weight: 700; color: #1B5E20; font-size: 0.88rem;">Level A-B: Free Flow (&lt; 2.0 p/m²)</div>
                    <div style="font-size: 0.78rem; color: #2E7D32; margin-top: 4px;">Normal walking speed unconstrained. Reverse and cross-flow easily accommodated without slowing.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                """
                <div style="background: #FFF3E0; border-left: 4px solid #E65100; padding: 12px; border-radius: 6px;">
                    <div style="font-weight: 700; color: #B25000; font-size: 0.88rem;">Level C-D: Restricted Flow (2.0 – 4.0 p/m²)</div>
                    <div style="font-size: 0.78rem; color: #8A3C00; margin-top: 4px;">Walking speed noticeably restricted. Involuntary contact occurs. Steward alert dispatched to monitor gates.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                """
                <div style="background: #FFEBEE; border-left: 4px solid #C62828; padding: 12px; border-radius: 6px;">
                    <div style="font-weight: 700; color: #C62828; font-size: 0.88rem;">Level E-F: Crush Hazard (&ge; 5.0 p/m²)</div>
                    <div style="font-size: 0.78rem; color: #B71C1C; margin-top: 4px;">Critical congestion. Flow stops. Potential shockwave and crush hazards. Immediate bypass gate release required.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

if __name__ == "__main__":
    try:
        st.set_page_config(
            page_title="SENTINEL - Crowd Safety Command Center",
            page_icon="🌿",
            layout="wide",
        )
    except Exception:
        pass
    try:
        from dashboard.components.theme import get_theme_css
        st.markdown(get_theme_css(st.session_state.get("backdrop_photo_shade", 0.10)), unsafe_allow_html=True)
    except Exception:
        pass
    render_density_heatmap_page()
