import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Event Management & Operational Schedules Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_event_management_page():
    st.markdown(
        render_page_hero(
            badge="Event Operations",
            title="Event Management & Operational Schedules",
            subtitle="Configure event boundaries, maximum attendee capacities, shift rotations, and steward rosters.",
            status_text="EVENT ACTIVE: MATCH DAY",
            status_type="safe",
            image_url="crowd_overview.jpg",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Event Profile & Boundary Details")
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Active Event Name", value="ISL Bengaluru FC vs. Kerala Blasters", disabled=True)
            st.text_input("Venue Host", value="Kanteerava Stadium & Concourse", disabled=True)
        with c2:
            st.number_input("Maximum Venue Capacity", value=25000, disabled=True)
            st.text_input("Authorized Ops Lead", value="OP-CHEST-01 (Active Shift)", disabled=True)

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
    render_event_management_page()
