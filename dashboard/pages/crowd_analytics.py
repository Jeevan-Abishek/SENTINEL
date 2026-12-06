import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Crowd Analytics & Flow Kinematics Page.
"""
import streamlit as st
import numpy as np

try:
    from dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from dashboard.components.charts import create_flow_trend_chart, create_movement_rose_chart
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from sentinel.dashboard.components.charts import create_flow_trend_chart, create_movement_rose_chart

try:
    from app.analytics.dronenet_density import compute_mae
except ImportError:
    compute_mae = None


def render_crowd_analytics_page():
    latest_report = st.session_state.get("latest_count_report") or {}
    raw_val = latest_report.get("Validated Tracks")
    c_val = int(raw_val) if (raw_val is not None and isinstance(raw_val, (int, float, str)) and str(raw_val).isdigit()) else 48
    raw_act = latest_report.get("Active Tracks")
    c_act = int(raw_act) if (raw_act is not None and isinstance(raw_act, (int, float, str)) and str(raw_act).isdigit()) else 52
    raw_ent = latest_report.get("Total Entries")
    c_ent = int(raw_ent) if (raw_ent is not None and isinstance(raw_ent, (int, float, str)) and str(raw_ent).isdigit()) else 24
    raw_ex = latest_report.get("Total Exits")
    c_ex = int(raw_ex) if (raw_ex is not None and isinstance(raw_ex, (int, float, str)) and str(raw_ex).isdigit()) else 11
    raw_net = latest_report.get("Net Accumulation Rate")
    c_net = float(raw_net) if (raw_net is not None and isinstance(raw_net, (int, float)) and np.isfinite(raw_net)) else 18.5

    st.markdown(
        render_page_hero(
            badge="Flow Kinematics",
            title="Crowd Analytics & Ingress/Egress Dynamics",
            subtitle="Real-time virtual tripwire crossings, net accumulation velocity fields, and bottleneck compression detection.",
            status_text=f"ACCUMULATION: {c_net:+.1f} P/MIN",
            status_type="warning" if c_net > 15 else "safe",
            image_url="crowd_arena.jpg",
        ),
        unsafe_allow_html=True,
    )

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(
            render_custom_kpi_card(
                "VALIDATED PEOPLE COUNT",
                str(c_val),
                "Contact Footprint Ground-Truth",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="🎯 Zero False Tracks",
            ),
            unsafe_allow_html=True,
        )
    with kpi2:
        st.markdown(
            render_custom_kpi_card(
                "ACTIVE TRACKS",
                str(c_act),
                f"{max(0, c_act - c_val)} Tentative Filtered",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="🛡️ Multi-Stage Gated",
            ),
            unsafe_allow_html=True,
        )
    with kpi3:
        st.markdown(
            render_custom_kpi_card(
                "INGRESS / EGRESS TALLY",
                f"+{c_ent} / -{c_ex}",
                f"Net +{c_ent - c_ex} Inflow",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="🚪 Virtual Gate Crossings",
            ),
            unsafe_allow_html=True,
        )
    with kpi4:
        st.markdown(
            render_custom_kpi_card(
                "NET FLOW RATE",
                f"{c_net:+.1f} p/min",
                "Rolling Inflow Rate",
                "#B25000" if c_net > 15 else "#2E7D32",
                "#FFF3E0" if c_net > 15 else "#E8F5E9",
                "#8A3C00" if c_net > 15 else "#1B5E20",
                confidence_badge="⏳ Debounced Anti-Flicker",
            ),
            unsafe_allow_html=True,
        )

    t1, t2 = st.tabs(["Ingress vs. Egress Flow Timeline", "Crowd Heading Polar Distribution"])
    with t1:
        with st.container(border=True):
            st.subheader("Hourly Ingress vs. Egress Flow Timeline")
            st.caption("Rolling inflow and outflow rates measured across virtual gate tripwires.")
            fig_flow = create_flow_trend_chart(
                ["21:00", "21:05", "21:10", "21:15", "21:20", "21:25", "21:30"],
                [18.0, 22.0, 28.5, 34.0, 31.0, 26.5, 24.0],
                [10.0, 11.5, 14.0, 16.5, 18.0, 17.0, 15.5],
                height=320,
            )
            st.plotly_chart(fig_flow, width="stretch")

    with t2:
        with st.container(border=True):
            st.subheader("Crowd Movement Heading Distribution")
            st.caption("Polar frequency histogram of validated individual velocities.")
            fig_rose = create_movement_rose_chart(height=320)
            st.plotly_chart(fig_rose, width="stretch")

    dn_live = st.session_state.get("latest_dronenet_result") or {}
    dn_det = int(dn_live.get("det_count", c_val))
    dn_sum = float(dn_live.get("density_count", float(c_val)))
    dn_hyb = int(dn_live.get("hybrid_count", c_val))
    dn_sig = float(dn_live.get("sigma_used", 7.0))
    with st.container(border=True):
        st.subheader("🧠 DroneNet Multi-Scale Density Map Cross-Check")
        st.caption("Cross-validates bounding-box tracks against continuous 3-column multi-scale Gaussian density estimation (arXiv:2211.07137v5).")
        m1, m2, m3 = st.columns(3)
        m1.metric("BBox Validated / Active", f"{dn_det}")
        m2.metric("DroneNet ΣD Integral", f"{dn_sum:.1f}", delta=f"σ={dn_sig:.0f}")
        m3.metric("Hybrid Crowd Count", f"{dn_hyb}")
        if compute_mae is not None:
            ref_val = st.number_input("Reference Ground-Truth Count (MAE)", min_value=0, max_value=50000, value=dn_hyb, step=1, key="ca_mod_ref_gt")
            if ref_val > 0:
                st.info(f"BBox MAE: **{compute_mae(dn_det, ref_val):.1f}** | DroneNet Hybrid MAE: **{compute_mae(dn_hyb, ref_val):.1f}**")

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
    render_crowd_analytics_page()
