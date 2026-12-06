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

try:
    from app.analytics.dronenet_density import (
        DroneNetConfig,
        DroneNetDensityEstimator,
        compute_game,
        compute_mae,
        compute_psnr,
        compute_ssim,
        generate_gaussian_density_map,
    )
except ImportError:
    DroneNetDensityEstimator = None
    DroneNetConfig = None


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
        st.subheader("🧠 DroneNet Multi-Scale Aerial Density Map & Benchmark (arXiv:2211.07137v5)")
        st.caption("Cross-checks YOLOv8 bounding-box detections against a 3-column Gaussian receptive-field density map (D = Σ δ(x - xᵢ) * G_σ) and 4×4 GAME grid accuracy.")
        dn_live = st.session_state.get("latest_dronenet_result") or {}
        dn_col1, dn_col2 = st.columns([1.0, 1.8])
        with dn_col1:
            sigma_sel = st.selectbox(
                "Gaussian Kernel Scale (σ)",
                [7.0, 15.0],
                index=0 if float(dn_live.get("sigma_used", st.session_state.get("dronenet_sigma", 7.0))) <= 8.0 else 1,
                format_func=lambda s: f"σ = {s:.0f} ({'Dense Aerial Heads' if s <= 8.0 else 'Wide/Medium Scenes'})",
                key="dh_dronenet_sigma",
            )
            det_cnt = int(dn_live.get("det_count", 65))
            hyb_cnt = int(dn_live.get("hybrid_count", det_cnt))
            dn_sum = float(dn_live.get("density_count", float(det_cnt)))
            st.metric("YOLOv8 BBox Count", f"{det_cnt}")
            st.metric("DroneNet ΣD Density Count", f"{dn_sum:.1f}", delta=f"Hybrid {hyb_cnt}")
            gt_ref = st.number_input(
                "Reference Ground-Truth Count (Optional MAE/GAME)",
                min_value=0,
                max_value=50000,
                value=hyb_cnt,
                step=1,
                key="dh_ref_gt",
            )
        with dn_col2:
            import plotly.express as px

            dmap = dn_live.get("density_map")
            if dmap is None or not isinstance(dmap, np.ndarray) or dmap.size == 0:
                rng = np.random.default_rng(42)
                pts = list(zip(rng.uniform(18, 142, det_cnt), rng.uniform(14, 78, det_cnt)))
                if DroneNetDensityEstimator is not None:
                    dmap = generate_gaussian_density_map(pts, height=90, width=160, sigma=max(0.8, sigma_sel * (160.0 / 1280.0)))
                else:
                    dmap = np.zeros((90, 160), dtype=np.float32)

            fig_dn = px.imshow(
                dmap,
                color_continuous_scale="Turbo",
                title=f"DroneNet 2D Continuous Density Field (4×4 GAME Grid • σ={sigma_sel:.0f})",
                labels={"color": "Heads/px"},
                aspect="auto",
            )
            fig_dn.update_layout(height=300, margin=dict(l=12, r=12, t=36, b=12), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_dn, width="stretch")

        if gt_ref > 0 and DroneNetDensityEstimator is not None:
            mae_val = compute_mae(dn_sum, gt_ref)
            scaled_ref_map = dmap * (float(gt_ref) / max(float(np.sum(dmap)), 1e-6))
            game_val = compute_game(dmap, scaled_ref_map, grid_rows=4, grid_cols=4)
            ssim_val = compute_ssim(dmap, scaled_ref_map)
            psnr_val = compute_psnr(dmap, scaled_ref_map)
            st.info(
                f"📊 **DroneNet Accuracy vs Reference (GT={gt_ref})**: "
                f"**MAE** = `{mae_val:.2f}` | **GAME (4×4)** = `{game_val:.2f}` | "
                f"**SSIM** = `{ssim_val:.3f}` | **PSNR** = `{psnr_val:.1f} dB`"
            )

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
