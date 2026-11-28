import re
import os
import shutil

APP_PATH = "dashboard/app.py"
SENTINEL_APP_PATH = "sentinel/dashboard/app.py"

with open(APP_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add import textwrap and clean_html near top imports
if "import textwrap" not in content:
    content = content.replace("import base64", "import base64\nimport textwrap")

if "def clean_html(" not in content:
    helper_code = '''
def clean_html(html_str: str) -> str:
    """Strip leading indentation from multi-line HTML strings so Streamlit markdown doesn't treat them as code blocks."""
    return textwrap.dedent(html_str).strip()
'''
    content = content.replace("from typing import Tuple, Optional, Dict, Any", "from typing import Tuple, Optional, Dict, Any" + helper_code)

# 2. Add imports for theme, widgets, charts
components_import = '''
try:
    from dashboard.components.theme import get_theme_css
    from dashboard.components.widgets import (
        render_page_hero,
        render_kpi_card,
        render_hitl_banner,
        render_audit_log_card,
    )
    from dashboard.components.charts import (
        create_occupancy_chart,
        create_risk_decomposition_chart,
        create_flow_trend_chart,
        create_risk_distribution_donut,
    )
    from dashboard.services.websocket_client import get_websocket_client
except ImportError:
    try:
        from sentinel.dashboard.components.theme import get_theme_css
        from sentinel.dashboard.components.widgets import (
            render_page_hero,
            render_kpi_card,
            render_hitl_banner,
            render_audit_log_card,
        )
        from sentinel.dashboard.components.charts import (
            create_occupancy_chart,
            create_risk_decomposition_chart,
            create_flow_trend_chart,
            create_risk_distribution_donut,
        )
        from sentinel.dashboard.services.websocket_client import get_websocket_client
    except ImportError:
        get_theme_css = None
        render_page_hero = None
        render_kpi_card = None
        render_hitl_banner = None
        render_audit_log_card = None
        create_occupancy_chart = None
        create_risk_decomposition_chart = None
        create_flow_trend_chart = None
        create_risk_distribution_donut = None
        get_websocket_client = None
'''

if "from dashboard.components.theme import get_theme_css" not in content:
    content = content.replace("from config import settings", "from config import settings\n" + components_import)

# 3. Dynamic get_theme_css injection after ECO_THEME_CSS
theme_inject = '''
st.markdown(ECO_THEME_CSS, unsafe_allow_html=True)
if "backdrop_photo_shade" not in st.session_state:
    st.session_state.backdrop_photo_shade = 0.28
if get_theme_css:
    st.markdown(get_theme_css(st.session_state.backdrop_photo_shade), unsafe_allow_html=True)
'''
if "st.session_state.backdrop_photo_shade" not in content:
    content = content.replace("st.markdown(ECO_THEME_CSS, unsafe_allow_html=True)", theme_inject.strip())

# 4. Upgrade render_header_bar to use render_page_hero
old_render_header = '''def render_header_bar(title: str, subtitle: str, badge_text: str = "🟢 LIVE CV PIPELINE ACTIVE", badge_type: str = "safe"):
    """Render sleek horizontal compact header bar with left title and right status pill."""
    pill_class = f"status-{badge_type}"
    return f"""
    <div class="sentinel-compact-header">
        <div class="header-left">
            <h2 class="header-title">{title}</h2>
            <div class="header-subtitle">{subtitle}</div>
        </div>
        <div class="header-right">
            <span class="status-pill {pill_class}">{badge_text}</span>
            <a href="http://localhost:8000/" target="_blank" style="margin-left: 8px; text-decoration: none; padding: 4px 10px; border-radius: 20px; font-weight: 700; font-size: 0.74rem; background: rgba(5,150,105,0.1); color: #059669; border: 1px solid rgba(5,150,105,0.25);">🌐 Executive View</a>
        </div>
    </div>
    """'''

new_render_header = '''def render_header_bar(title: str, subtitle: str, badge_text: str = "🟢 LIVE CV PIPELINE ACTIVE", badge_type: str = "safe", image_url: Optional[str] = None):
    """Render sleek editorial split-view hero banner with left frosted panel and right shaded crowd photo."""
    hero_images = {
        "overview": "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1400&q=85",
        "monitoring": "https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?auto=format&fit=crop&w=1400&q=85",
        "map": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1400&q=85",
        "zone": "https://images.unsplash.com/photo-1524368535928-5b5e00ddc76b?auto=format&fit=crop&w=1400&q=85",
        "analytics": "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=85",
        "risk": "https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=85",
        "settings": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1400&q=85",
    }
    t_lower = title.lower()
    selected_img = image_url
    if not selected_img:
        for k, url in hero_images.items():
            if k in t_lower:
                selected_img = url
                break
    if not selected_img:
        selected_img = hero_images["overview"]

    clean_title = title.replace("📊 ", "").replace("🎯 ", "").replace("🗺️ ", "").replace("📍 ", "").replace("👥 ", "").replace("⚠️ ", "").replace("⚙️ ", "")

    if render_page_hero:
        return render_page_hero(
            badge="Command Module",
            title=clean_title,
            subtitle=subtitle,
            status_text=badge_text,
            status_type=badge_type,
            image_url=selected_img,
        )

    pill_class = f"status-{badge_type}"
    return f"""
    <div class="sentinel-compact-header">
        <div class="header-left">
            <h2 class="header-title">{title}</h2>
            <div class="header-subtitle">{subtitle}</div>
        </div>
        <div class="header-right">
            <span class="status-pill {pill_class}">{badge_text}</span>
            <a href="http://localhost:8000/" target="_blank" style="margin-left: 8px; text-decoration: none; padding: 4px 10px; border-radius: 20px; font-weight: 700; font-size: 0.74rem; background: rgba(5,150,105,0.1); color: #059669; border: 1px solid rgba(5,150,105,0.25);">🌐 Executive View</a>
        </div>
    </div>
    """'''

if old_render_header in content:
    content = content.replace(old_render_header, new_render_header)

# 5. Add Backdrop Shade slider to sidebar in main()
old_sidebar_brand = '''    # Sidebar Brand
    st.sidebar.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; padding: 6px 0 10px 0;">
            <span style="font-size: 2rem;">🌿</span>
            <div>
                <h2 style="margin: 0; color: #FFFFFF; font-size: 1.35rem; font-weight: 700; letter-spacing: -0.01em;">SENTINEL</h2>
                <p style="margin: 0; color: #A7F3D0; font-size: 0.74rem; letter-spacing: 0.05em; font-weight: 600;">SEE • UNDERSTAND • WARN</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )'''

new_sidebar_brand = '''    # Sidebar Brand
    st.sidebar.markdown(
        clean_html("""
        <div style="display: flex; align-items: center; gap: 10px; padding: 6px 0 10px 0;">
            <div style="width: 38px; height: 38px; border-radius: 10px; background: linear-gradient(135deg, #0f172a 0%, #064e3b 100%); display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 8px rgba(5,150,105,0.25);">
                <span style="font-size: 1.25rem;">🌿</span>
            </div>
            <div>
                <h2 style="margin: 0; color: #0f172a; font-size: 1.25rem; font-weight: 800; letter-spacing: -0.02em;">SENTINEL</h2>
                <p style="margin: 0; color: #059669; font-size: 0.70rem; letter-spacing: 0.08em; font-weight: 700;">SEE • UNDERSTAND • WARN</p>
            </div>
        </div>
        """),
        unsafe_allow_html=True,
    )

    # Backdrop Photo Shade Slider
    if "backdrop_photo_shade" not in st.session_state:
        st.session_state.backdrop_photo_shade = 0.28

    shade_val = st.sidebar.slider(
        "🖼️ Backdrop Photo Shade",
        min_value=0.10,
        max_value=0.55,
        value=float(st.session_state.backdrop_photo_shade),
        step=0.02,
        help="Adjust opacity of shaded aerial crowd-safety surveillance photograph",
        key="backdrop_shade_slider",
    )
    if shade_val != st.session_state.backdrop_photo_shade:
        st.session_state.backdrop_photo_shade = shade_val
        st.rerun()'''

if old_sidebar_brand in content:
    content = content.replace(old_sidebar_brand, new_sidebar_brand)

# 6. Fix raw HTML leaks in predictive horizon block
old_ew_markdown = '''        st.markdown(
            f"""
            <div class="telemetry-card">'''

new_ew_markdown = '''        st.markdown(
            clean_html(f"""
            <div class="telemetry-card">'''

if old_ew_markdown in content:
    content = content.replace(old_ew_markdown, new_ew_markdown)
    # also wrap the closing of that markdown
    content = content.replace('            </div>\n            """,\n            unsafe_allow_html=True,\n        )', '            </div>\n            """),\n            unsafe_allow_html=True,\n        )')

# Write updated content to both dashboard/app.py and sentinel/dashboard/app.py
with open(APP_PATH, "w", encoding="utf-8") as f:
    f.write(content)
print(f"Patched: {APP_PATH}")

with open(SENTINEL_APP_PATH, "w", encoding="utf-8") as f:
    f.write(content)
print(f"Patched: {SENTINEL_APP_PATH}")
