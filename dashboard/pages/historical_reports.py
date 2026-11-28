import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Historical Telemetry & Post-Incident Review Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_historical_reports_page():
    st.markdown(
        render_page_hero(
            badge="Historical Intelligence",
            title="Historical Event Telemetry & Post-Incident Review",
            subtitle="Audit historical crowd accumulation, peak density spikes, operator response latency, and safety compliance records.",
            status_text="AUDIT TRAIL SECURED",
            status_type="safe",
            image_url="crowd_overview.jpg",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Event Telemetry Export")
        st.download_button("📥 Export Event Telemetry (JSON)", data='{"event": "Kanteerava", "status": "nominal"}', file_name="SENTINEL_Event_Log.json", mime="application/json")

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
    render_historical_reports_page()
