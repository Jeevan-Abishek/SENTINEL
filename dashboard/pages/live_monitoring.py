import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Live Optical & Drone Surveillance Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_live_monitoring_page():
    try:
        from dashboard.app import render_live_monitoring
        render_live_monitoring()
    except Exception:
        st.markdown(
            render_page_hero(
                badge="Computer Vision Stream",
                title="Live Optical & Aerial Drone Surveillance",
                subtitle="Real-time YOLOv8-Nano INT8 person detection, bottom-center ground footprint localization, and trajectory velocity tracking.",
                status_text="30 FPS • INT8 VECTORIZED",
                status_type="safe",
                image_url="crowd_drone.jpg",
            ),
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
    render_live_monitoring_page()
