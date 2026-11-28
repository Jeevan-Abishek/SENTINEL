import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Explainable 5-Factor Risk Monitoring Page.
"""
import streamlit as st
import pandas as pd
import numpy as np

try:
    from dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from dashboard.components.charts import create_risk_decomposition_chart
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero, render_custom_kpi_card
    from sentinel.dashboard.components.charts import create_risk_decomposition_chart


def render_risk_monitoring_page():
    raw_latest_risk = st.session_state.get("latest_risk_assessment")
    if raw_latest_risk is not None:
        if hasattr(raw_latest_risk, "model_dump"):
            latest_risk = raw_latest_risk.model_dump()
        elif hasattr(raw_latest_risk, "__dict__") and not isinstance(raw_latest_risk, dict):
            latest_risk = dict(raw_latest_risk.__dict__)
        elif isinstance(raw_latest_risk, dict):
            latest_risk = dict(raw_latest_risk)
        else:
            latest_risk = {}
    else:
        latest_risk = None

    r_score = float(latest_risk.get("risk_score", 64.0)) if latest_risk else 64.0
    r_lvl = str(latest_risk.get("risk_level", "warning")).upper() if latest_risk else ("WARNING" if r_score >= 60.0 else "SAFE")
    status_type = "critical" if r_lvl in ["CRITICAL", "EMERGENCY", "ALERT"] else ("warning" if r_lvl == "WARNING" else "safe")

    st.markdown(
        render_page_hero(
            badge="Risk Decomposition",
            title="Explainable 5-Factor Risk Scoring Engine",
            subtitle="Continuous multi-factor convex combination: Density, Occupancy, Movement Variance, Flow Imbalance, and Bottleneck Pressure.",
            status_text=f"COMPOSITE INDEX: {r_score:.1f} / 100 ({r_lvl})",
            status_type=status_type,
            image_url="crowd_arena.jpg",
        ),
        unsafe_allow_html=True,
    )

    lead_time = float(latest_risk.get("lead_time_min", 4.2) or 4.2) if latest_risk else 4.2
    top_drivers = latest_risk.get("top_drivers", ["density", "movement"]) if latest_risk else ["density", "movement"]
    top_driver_str = top_drivers[0].upper() if top_drivers else "NOMINAL"

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(
            render_custom_kpi_card(
                "COMPOSITE RISK INDEX",
                f"{r_score:.1f} / 100",
                f"{r_lvl} Safety Tier",
                "#C62828" if status_type == "critical" else ("#B25000" if status_type == "warning" else "#2E7D32"),
                "#FFEBEE" if status_type == "critical" else ("#FFF3E0" if status_type == "warning" else "#E8F5E9"),
                "#C62828" if status_type == "critical" else ("#B25000" if status_type == "warning" else "#2E7D32"),
                confidence_badge="🎯 Convex Weighting",
            ),
            unsafe_allow_html=True,
        )
    with kpi2:
        st.markdown(
            render_custom_kpi_card(
                "PRIMARY RISK DRIVER",
                top_driver_str,
                "Dominant Stressor",
                "#B25000" if status_type != "safe" else "#2E7D32",
                "#FFF3E0" if status_type != "safe" else "#E8F5E9",
                "#8A3C00" if status_type != "safe" else "#1B5E20",
                confidence_badge="🔍 PCA / Attribution",
            ),
            unsafe_allow_html=True,
        )
    with kpi3:
        st.markdown(
            render_custom_kpi_card(
                "PREDICTIVE LEAD HORIZON",
                f"~{lead_time:.1f} min",
                "Advance Decision Window",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="⏳ Trend Regression",
            ),
            unsafe_allow_html=True,
        )
    with kpi4:
        st.markdown(
            render_custom_kpi_card(
                "HYSTERESIS BUFFER",
                "Δ = 3.0 pts",
                "2-Frame De-escalation Gate",
                "#2E7D32",
                "#E8F5E9",
                "#1B5E20",
                confidence_badge="🛡️ Zero Flicker",
            ),
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.subheader("5-Factor Risk Score Contribution")
        st.caption("Convex weighted combination across the 5 core physical dimensions of crowd turbulence.")

        factors_map = {}
        if latest_risk and latest_risk.get("factors"):
            for f in latest_risk["factors"]:
                name = str(f.get("name", "")).replace("_", " ").title() if isinstance(f, dict) else str(getattr(f, "name", "")).replace("_", " ").title()
                contrib = float(f.get("contribution", 0.0)) if isinstance(f, dict) else float(getattr(f, "contribution", 0.0))
                factors_map[name] = round(contrib, 1)

        if not factors_map:
            factors_map = {
                "Spatial Density": 22.5,
                "Occupancy Ratio": 16.0,
                "Movement Variance": 11.5,
                "Flow Imbalance": 8.0,
                "Bottleneck Index": 6.0,
            }

        fig = create_risk_decomposition_chart(factors_map, height=280)
        st.plotly_chart(fig, width="stretch")

    # Explainability & Recommended Actions Card
    with st.container(border=True):
        st.subheader("🔍 Explainable Root-Cause Analysis & Action Protocol")
        explanation = latest_risk.get("explanation") if latest_risk else None
        if not explanation:
            explanation = (
                f"⚠️ WARNING condition in scene (Score: {r_score:.1f}/100): "
                f"Elevated stress driven by {top_driver_str.lower()}. "
                f"Active operator monitoring and standby controls recommended."
            )
        st.info(f"**Narrative Assessment:** {explanation}")

        actions = latest_risk.get("recommended_actions") if latest_risk else None
        if not actions:
            actions = [
                "Increase monitoring frequency at turnstile gates",
                "Prepare crowd control measures and standby stewards",
                "Preemptive Early Warning: Regulate ingress turnstiles and open auxiliary routes",
            ]

        st.markdown("**Recommended Operator & Ground Steward Actions:**")
        for a in actions:
            st.markdown(f"- 📋 {a}")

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
    render_risk_monitoring_page()
