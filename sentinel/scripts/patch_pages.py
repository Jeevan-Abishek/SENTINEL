import os

PAGES_MAP = {
    'alert_center.py': 'render_alert_center_page',
    'crowd_analytics.py': 'render_crowd_analytics_page',
    'crowd_tracking.py': 'render_crowd_tracking_page',
    'density_heatmap.py': 'render_density_heatmap_page',
    'digital_map.py': 'render_digital_map_page',
    'event_management.py': 'render_event_management_page',
    'historical_reports.py': 'render_historical_reports_page',
    'live_monitoring.py': 'render_live_monitoring_page',
    'overview.py': 'render_overview_page',
    'person_detection.py': 'render_person_detection_page',
    'risk_monitoring.py': 'render_risk_monitoring_page',
    'system_settings.py': 'render_system_settings_page',
    'zone_management.py': 'render_zone_management_page',
}

header_code = """import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""

def update_page(filepath, fn_name):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Add header if not present
    if '_ws_root = Path(__file__)' not in content:
        content = header_code + content

    # Add main if not present
    if '__main__' not in content:
        footer = f"""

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
    {fn_name}()
"""
        content = content.rstrip() + footer

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == '__main__':
    for d in ['dashboard/pages', 'sentinel/dashboard/pages']:
        for fname, fn in PAGES_MAP.items():
            fpath = os.path.join(d, fname)
            if os.path.exists(fpath):
                update_page(fpath, fn)
                print(f'Updated {fpath}')
