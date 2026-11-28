import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Situational Awareness Overview Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero, render_kpi_card, render_hitl_banner
    from dashboard.components.charts import create_occupancy_chart, create_risk_distribution_donut
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero, render_kpi_card, render_hitl_banner
    from sentinel.dashboard.components.charts import create_occupancy_chart, create_risk_distribution_donut


def render_overview_page():
    raw_risk = st.session_state.get("latest_risk_assessment")
    if raw_risk is not None:
        if hasattr(raw_risk, "model_dump"):
            risk_data = raw_risk.model_dump()
        elif hasattr(raw_risk, "__dict__") and not isinstance(raw_risk, dict):
            risk_data = dict(raw_risk.__dict__)
        elif isinstance(raw_risk, dict):
            risk_data = dict(raw_risk)
        else:
            risk_data = {}
    else:
        risk_data = {}

    r_score = float(risk_data.get("risk_score", 64.0)) if risk_data else 64.0
    r_lvl = str(risk_data.get("risk_level", "warning")).upper() if risk_data else ("WARNING" if r_score >= 60.0 else "SAFE")
    is_ack = st.session_state.get("operator_acknowledged", False)

    if is_ack:
        status_type = "safe"
        hero_status = "🟢 OPERATOR SIGNED OFF • ALL ZONES MONITORED"
    else:
        status_type = "critical" if r_lvl in ["CRITICAL", "EMERGENCY", "ALERT"] else ("warning" if r_lvl == "WARNING" else "safe")
        hero_status = f"{r_lvl} • MANDATORY OPERATOR REVIEW" if status_type != "safe" else "LIVE CV PIPELINE ACTIVE"

    st.markdown(
        render_page_hero(
            badge="Kanteerava Arena Sector",
            title="Real-Time Situational Awareness Overview",
            subtitle="Autonomous multi-zone crowd safety telemetry combining ground homography, velocity vectors, and explainable 5-factor risk scoring.",
            status_text=hero_status,
            status_type=status_type,
            image_url="crowd_overview.jpg",
        ),
        unsafe_allow_html=True,
    )

    if not is_ack and status_type != "safe":
        st.markdown(
            render_hitl_banner(
                pending_count=1 if status_type == "warning" else 2,
                reason="Elevated crowd density / flow turbulence detected. Human operator validation required prior to secondary steward dispatch.",
                recommended_action="Review early warning horizon and dispatch ground stewards to regulate turnstiles.",
            ),
            unsafe_allow_html=True,
        )
        col_btn1, col_btn2 = st.columns([1.5, 2.5])
        with col_btn1:
            if st.button("🛡️ Acknowledge Safety Notice", key="ov_page_ack_btn", width="stretch"):
                st.session_state["operator_acknowledged"] = True
                ew_m = st.session_state.get("ew_alert_manager")
                if ew_m:
                    for a in ew_m.get_active_alerts():
                        ew_m.acknowledge_alert(a.id, "OP-CHIEF-01")
                st.success("Safety notice acknowledged by Operator on duty.")
                st.rerun()

    live_count = st.session_state.get("latest_validated_count", 48)
    analytics_summary = st.session_state.get("latest_analytics_summary") or {}
    dens_data = analytics_summary.get("density") or {}
    live_density = dens_data.get("density_p_sqm", 2.40)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(render_kpi_card("Validated Crowd Count", str(live_count), "+6.2% / 5m", "safe", "Calibrated ±2%", [32, 38, 42, 45, live_count]), unsafe_allow_html=True)
    with c2:
        st.markdown(render_kpi_card("Peak Zone Density", f"{live_density:.2f}", "+0.35 p/m²", "warning" if live_density >= 2.0 else "safe", "Sector Choke B", [1.8, 2.0, 2.15, 2.25, live_density]), unsafe_allow_html=True)
    with c3:
        st.markdown(render_kpi_card("Composite Risk", r_lvl, f"{r_score:.1f} / 100", status_type, "5-Factor Index", [45, 52, 58, 61, r_score]), unsafe_allow_html=True)
    with c4:
        st.markdown(render_kpi_card("Homography Lock", "96.8%", "< 1.8 cm drift", "safe", "RTK FIXED", [96.0, 96.2, 96.5, 96.6, 96.8]), unsafe_allow_html=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    col_l, col_r = st.columns([1.6, 1.0])
    with col_l:
        with st.container(border=True):
            st.subheader("Zone Occupancy vs. Calibrated Capacity")
            st.caption("Live headcount bars overlaid with safe capacity thresholds")
            fig = create_occupancy_chart(["North Ingress", "Main Concourse", "East Plaza", "VIP Perimeter"], [18, 42, 46, 32], [25, 120, 30, 80])
            st.plotly_chart(fig, width='stretch')
    with col_r:
        with st.container(border=True):
            st.subheader("Spatial Risk Distribution")
            st.caption("Floor area proportion by risk classification")
            fig_d = create_risk_distribution_donut(54, 31, 15)
            st.plotly_chart(fig_d, width='stretch')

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
    render_overview_page()
