import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — System Calibration & Algorithmic Weights Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_system_settings_page():
    st.markdown(
        render_page_hero(
            badge="System Calibration",
            title="System Calibration & Algorithmic Weights",
            subtitle="Tune YOLO detection confidence thresholds, IoU non-maximum suppression, and normalized 5-factor risk engine weights.",
            status_text="WEIGHTS NORMALIZED (Σ=1.00)",
            status_type="safe",
            image_url="crowd_overview.jpg",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Risk Engine Weights (Target Σ = 1.00)")
        w1 = st.slider("Spatial Density Weight", 0.0, 1.0, 0.30, 0.05)
        w2 = st.slider("Occupancy Ratio Weight", 0.0, 1.0, 0.20, 0.05)
        w3 = st.slider("Movement Velocity Variance Weight", 0.0, 1.0, 0.20, 0.05)
        w4 = st.slider("Ingress/Egress Flow Imbalance Weight", 0.0, 1.0, 0.15, 0.05)
        w5 = st.slider("Geometric Bottleneck Pressure Weight", 0.0, 1.0, 0.15, 0.05)
        total = w1 + w2 + w3 + w4 + w5
        st.caption(f"Normalized Total: Σ = {total:.2f}")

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
    render_system_settings_page()
