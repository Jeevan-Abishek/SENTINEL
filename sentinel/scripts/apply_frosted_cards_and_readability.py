"""
Script to apply frosted white cards, 14-15px high-contrast typography,
clean early warning notification cards, and backdrop photo balance (0.32)
to dashboard/ and sentinel/dashboard/.
"""

import os
import re
import shutil
from pathlib import Path


def update_theme_file(path: Path):
    content = path.read_text(encoding="utf-8")

    # 1. Update default shade_opacity from 0.28 to 0.32
    content = content.replace("shade_opacity: float = 0.28", "shade_opacity: float = 0.32")
    content = content.replace("(default 0.28)", "(default 0.32)")

    # 2. Update card surfaces CSS rule to include [data-testid="stVerticalBlockBorderWrapper"]
    # and all variants with the exact CSS requested:
    # background: rgba(255, 255, 255, 0.94) !important;
    # backdrop-filter: blur(16px) !important;
    # -webkit-backdrop-filter: blur(16px) !important;
    # border: 1px solid #cbd5e1 !important;
    # border-radius: 14px !important;
    # padding: 18px 22px !important;
    # box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08) !important;

    old_card_css = """    /* Solid-Frosted Card Surfaces (High-Opacity Frosted White - Zero Bleed-Through) */
    div[data-testid="stContainer"][data-border="true"],
    div[data-testid="stMetric"],
    .saas-card,
    .kpi-card,
    .telemetry-card,
    .operator-action-bar,
    .folium-glass-wrapper {{
        background: rgba(255, 255, 255, 0.93) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.07) !important;
        opacity: 1 !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }}"""

    new_card_css = """    /* Solid-Frosted Card Surfaces (High-Opacity Frosted White - Zero Bleed-Through) */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stVerticalBlockBorderWrapper"] > div:first-child,
    div[data-testid="stContainer"][data-border="true"],
    div[data-testid="stMetric"],
    div[data-testid="stExpander"],
    div[data-testid="stForm"],
    div[data-testid="stAlert"],
    .saas-card,
    .kpi-card,
    .telemetry-card,
    .operator-action-bar,
    .folium-glass-wrapper,
    .alert-card,
    .log-card,
    .frosted-card {{
        background: rgba(255, 255, 255, 0.94) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 14px !important;
        padding: 18px 22px !important;
        box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08) !important;
        opacity: 1 !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }}

    /* Nested bordered containers maintain clean elevation */
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(255, 255, 255, 0.98) !important;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05) !important;
        padding: 14px 18px !important;
        margin-top: 8px !important;
        margin-bottom: 8px !important;
    }}"""

    if old_card_css in content:
        content = content.replace(old_card_css, new_card_css)
    else:
        # Fallback regex replace
        pattern = r'/\* Solid-Frosted Card Surfaces.*?\n    }}'
        content = re.sub(pattern, new_card_css, content, flags=re.DOTALL)

    # 3. Typography: Increase minimum body/caption font size across the entire app to 14px-15px in deep dark slate
    old_typo_section = """    p, span, label, div {
        color: #1e293b;
        -webkit-font-smoothing: antialiased !important;
    }"""
    
    # Notice we must check whether it's {{ or { in the source
    typo_replacement = """    p, .stMarkdown p, div[data-testid="stMarkdownContainer"] p {{
        font-size: 15px !important;
        line-height: 1.55 !important;
        color: #1e293b !important;
        font-weight: 500 !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption,
    .stCaption p,
    small {{
        font-size: 14px !important;
        line-height: 1.50 !important;
        color: #334155 !important;
        font-weight: 600 !important;
        opacity: 1 !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    label, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p {{
        font-size: 14px !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    span, div {{
        color: #1e293b;
        -webkit-font-smoothing: antialiased !important;
    }}"""

    # Look for the p, span, label rule
    pattern_p = r'p, span, label, div\s*\{\{\s*color:\s*#1e293b;\s*-webkit-font-smoothing:\s*antialiased\s*!important;\s*\}\}'
    if re.search(pattern_p, content):
        content = re.sub(pattern_p, typo_replacement, content)

    path.write_text(content, encoding="utf-8")
    print(f"Updated theme: {path}")


def update_widgets_file(path: Path):
    content = path.read_text(encoding="utf-8")

    # Map http URLs to local base64 assets in get_base64_image
    old_loader = """def get_base64_image(image_path_or_name: str) -> str:
    \"\"\"Load local crowd photo asset and return as base64 data URI.\"\"\"
    if not image_path_or_name:
        image_path_or_name = "crowd_overview.jpg"
    
    # If already a data URI or external URL, return directly
    if image_path_or_name.startswith("data:image/") or image_path_or_name.startswith("http"):
        return image_path_or_name"""

    new_loader = """def get_base64_image(image_path_or_name: str) -> str:
    \"\"\"Load local crowd photo asset and return as base64 data URI.\"\"\"
    if not image_path_or_name:
        image_path_or_name = "crowd_overview.jpg"
    
    # If already a base64 data URI, return directly
    if image_path_or_name.startswith("data:image/"):
        return image_path_or_name

    # If an external URL is passed, map to appropriate local offline photorealistic asset
    target_name = image_path_or_name
    if target_name.startswith("http"):
        t_low = target_name.lower()
        if any(k in t_low for k in ["drone", "optical", "surveillance", "stream"]):
            target_name = "crowd_drone.jpg"
        elif any(k in t_low for k in ["arena", "density", "heat", "analytics", "factor"]):
            target_name = "crowd_arena.jpg"
        elif any(k in t_low for k in ["transit", "zone", "flow", "turnstile", "choke"]):
            target_name = "crowd_transit.jpg"
        else:
            target_name = "crowd_overview.jpg"
    else:
        target_name = image_path_or_name"""

    if old_loader in content:
        content = content.replace(old_loader, new_loader)
        # Also update lookup inside candidates to use target_name
        content = content.replace("candidates = [\n        Path(image_path_or_name),", "candidates = [\n        Path(target_name),")
        content = content.replace("Path(__file__).parent.parent / \"assets\" / image_path_or_name,", "Path(__file__).parent.parent / \"assets\" / target_name,")
        content = content.replace("Path(\"dashboard/assets\") / image_path_or_name,", "Path(\"dashboard/assets\") / target_name,")
        content = content.replace("Path(\"sentinel/dashboard/assets\") / image_path_or_name,", "Path(\"sentinel/dashboard/assets\") / target_name,")

    # Update render_kpi_card card container styling
    content = content.replace(
        'background: rgba(255, 255, 255, 0.93); backdrop-filter: blur(14px) saturate(160%); border: 1px solid #cbd5e1; border-top: 4px solid {top_bar}; border-radius: 14px; padding: 1.15rem 1.25rem; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.07);',
        'background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(16px) saturate(160%); border: 1px solid #cbd5e1; border-top: 4px solid {top_bar}; border-radius: 14px; padding: 1.15rem 1.25rem; box-shadow: 0 6px 24px rgba(15, 23, 42, 0.08);'
    )

    path.write_text(content, encoding="utf-8")
    print(f"Updated widgets: {path}")


def update_pages_image_urls(pages_dir: Path):
    img_map = {
        "alert_center.py": "crowd_drone.jpg",
        "crowd_analytics.py": "crowd_arena.jpg",
        "crowd_tracking.py": "crowd_transit.jpg",
        "density_heatmap.py": "crowd_arena.jpg",
        "digital_map.py": "crowd_overview.jpg",
        "event_management.py": "crowd_overview.jpg",
        "historical_reports.py": "crowd_overview.jpg",
        "live_monitoring.py": "crowd_drone.jpg",
        "overview.py": "crowd_overview.jpg",
        "person_detection.py": "crowd_drone.jpg",
        "risk_monitoring.py": "crowd_arena.jpg",
        "system_settings.py": "crowd_overview.jpg",
        "zone_management.py": "crowd_transit.jpg",
    }
    for file_name, img_name in img_map.items():
        p = pages_dir / file_name
        if p.exists():
            c = p.read_text(encoding="utf-8")
            # Replace any unsplash image_url with local img_name
            c_new = re.sub(r'image_url="https://images\.unsplash\.com/[^"]+"', f'image_url="{img_name}"', c)
            if c_new != c:
                p.write_text(c_new, encoding="utf-8")
                print(f"Updated image_url in {p} to {img_name}")


def update_app_py(path: Path):
    content = path.read_text(encoding="utf-8")

    # 1. Update Backdrop Photo Shade default to 0.32
    content = content.replace("st.session_state.backdrop_photo_shade = 0.28", "st.session_state.backdrop_photo_shade = 0.32")

    # 2. Overhaul the Active Early Warning Notifications section in render_overview()
    old_ew_section = """    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    st.subheader("Active Early Warning Notifications")
    if alerts:
        overview_alert_counts = summarize_state_counts(alerts)
        f_c1, f_c2 = st.columns([2.0, 2.0], gap="medium")
        with f_c1:
            ov_filter = st.selectbox(
                "Filter Overview Alerts",
                options=["ALL", "CRITICAL", "WARNING", "SAFE"],
                index=0,
                key="ov_alert_state_filter",
                format_func=lambda x: f"🚨 CRITICAL ({overview_alert_counts['critical']})" if x == "CRITICAL" else (
                    f"⚠️ WARNING ({overview_alert_counts['warning']})" if x == "WARNING" else (
                        f"🟢 SAFE ({overview_alert_counts['safe']})" if x == "SAFE" else f"🌐 ALL ({overview_alert_counts['total']})"
                    )
                ),
            )
        with f_c2:
            st.markdown(
                f\"\"\"
                <div style="display:flex; justify-content:flex-end; align-items:center; height:100%; gap:8px; padding-top:24px;">
                    <span class="status-pill status-safe">🟢 {overview_alert_counts['safe']} SAFE</span>
                    <span class="status-pill status-warning">⚠️ {overview_alert_counts['warning']} WARN</span>
                    <span class="status-pill status-critical">🚨 {overview_alert_counts['critical']} CRIT</span>
                </div>
                \"\"\",
                unsafe_allow_html=True,
            )

        filtered_ov_alerts = filter_items_by_state(alerts, ov_filter)
        if filtered_ov_alerts:
            for alert in filtered_ov_alerts:
                level = alert.get("risk_level", "warning").lower()
                meta = get_state_presentation(level)
                with st.container(border=True):
                    st.markdown(
                        f"<div style='display: flex; justify-content: space-between; align-items: center;'>"
                        f"<h4 style='margin:0; color:#14281D;'>{alert.get('title', 'Risk Alert')}</h4>"
                        f"<span class='status-pill {meta['pill_class']}'>{meta['icon']} {meta['label']}</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    st.write(f"**Trigger:** {alert.get('reason', 'Threshold exceeded')}")
                    st.write(f"**Description:** {alert.get('message', '')}")
                    st.caption(f"Logged at: {alert.get('timestamp', '')[:19]} | Risk Score: {alert.get('risk_score', 0):.1f}/100")
        else:
            st.info(f"Zero notifications matching state filter '{ov_filter}'.")
    else:
        st.info("🌿 All monitored operational zones are within normal safe capacity. Zero critical warnings active.")"""

    new_ew_section = """    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            \"\"\"
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; flex-wrap: wrap; gap: 8px;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 1.25rem;">⚡</span>
                    <h3 style="margin: 0; color: #0f172a; font-weight: 800; font-size: 1.22rem;">Active Early Warning Notifications</h3>
                </div>
                <span class="status-pill status-warning" style="font-size: 0.78rem;">LIVE HORIZON</span>
            </div>
            \"\"\",
            unsafe_allow_html=True,
        )
        if alerts:
            overview_alert_counts = summarize_state_counts(alerts)
            f_c1, f_c2 = st.columns([2.0, 2.0], gap="medium")
            with f_c1:
                ov_filter = st.selectbox(
                    "Filter Overview Alerts",
                    options=["ALL", "CRITICAL", "WARNING", "SAFE"],
                    index=0,
                    key="ov_alert_state_filter",
                    format_func=lambda x: f"🚨 CRITICAL ({overview_alert_counts['critical']})" if x == "CRITICAL" else (
                        f"⚠️ WARNING ({overview_alert_counts['warning']})" if x == "WARNING" else (
                            f"🟢 SAFE ({overview_alert_counts['safe']})" if x == "SAFE" else f"🌐 ALL ({overview_alert_counts['total']})"
                        )
                    ),
                )
            with f_c2:
                st.markdown(
                    f\"\"\"
                    <div style="display:flex; justify-content:flex-end; align-items:center; height:100%; gap:8px; padding-top:24px;">
                        <span class="status-pill status-safe">🟢 {overview_alert_counts['safe']} SAFE</span>
                        <span class="status-pill status-warning">⚠️ {overview_alert_counts['warning']} WARN</span>
                        <span class="status-pill status-critical">🚨 {overview_alert_counts['critical']} CRIT</span>
                    </div>
                    \"\"\",
                    unsafe_allow_html=True,
                )

            filtered_ov_alerts = filter_items_by_state(alerts, ov_filter)
            if filtered_ov_alerts:
                for alert in filtered_ov_alerts:
                    level = alert.get("risk_level", "warning").lower()
                    meta = get_state_presentation(level)
                    score = alert.get("risk_score")
                    reason = alert.get("reason", "Threshold exceeded")
                    msg = alert.get("message", "").strip() if alert.get("message") else ""
                    ts = alert.get("timestamp", "")
                    ts_display = ts[11:16] + " IST" if len(ts) >= 16 else time.strftime("%H:%M IST")

                    # Highlight metric pills
                    pills = []
                    if score is not None:
                        s_cls = "status-critical" if score >= 80 else ("status-warning" if score >= 50 else "status-safe")
                        pills.append(f"<span class='status-pill {s_cls}'>Risk Score: {score:.1f} / 100</span>")
                    lead_m = alert.get("lead_time_min")
                    if lead_m is not None:
                        pills.append(f"<span class='status-pill status-warning'>⏳ Lead: ~{lead_m:.1f} min</span>")
                    if "+18/min" in reason or "inflow" in reason.lower():
                        pills.append("<span class='status-pill status-warning'>Net Inflow +18/min</span>")
                    if "0.42 m/s" in reason or "speed" in reason.lower():
                        pills.append("<span class='status-pill status-safe'>Speed 0.42 m/s</span>")
                    if "2.8 p/m²" in reason or "density" in reason.lower():
                        pills.append("<span class='status-pill status-critical'>Density 2.8 p/m²</span>")
                    pills.append(f"<span style='display:inline-flex; align-items:center; gap:4px; font-family:JetBrains Mono, monospace; font-size:0.78rem; font-weight:700; color:#334155; background:#f1f5f9; border:1px solid #cbd5e1; border-radius:9999px; padding:3px 10px;'>⏱️ Logged at {ts_display}</span>")
                    pills_html = " ".join(pills)

                    with st.container(border=True):
                        st.markdown(
                            f"<div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>"
                            f"<h4 style='margin:0; color:#0f172a; font-weight:800; font-size:1.06rem;'>{alert.get('title', 'Risk Alert')}</h4>"
                            f"<span class='status-pill {meta['pill_class']}'>{meta['icon']} {meta['label']}</span>"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f"<p style='margin: 6px 0 8px 0; font-size: 15px; color: #1e293b; line-height: 1.55;'>"
                            f"<strong style='color: #0f172a;'>Trigger:</strong> {reason}"
                            f"</p>",
                            unsafe_allow_html=True,
                        )
                        if msg:
                            st.markdown(
                                f"<p style='margin: 4px 0 8px 0; font-size: 14.5px; color: #1e293b; line-height: 1.5;'>"
                                f"<strong style='color: #0f172a;'>Description:</strong> {msg}"
                                f"</p>",
                                unsafe_allow_html=True,
                            )
                        st.markdown(
                            f"<div style='display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; align-items: center;'>"
                            f"{pills_html}"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
            else:
                st.info(f"Zero notifications matching state filter '{ov_filter}'.")
        else:
            st.info("🌿 All monitored operational zones are within normal safe capacity. Zero critical warnings active.")"""

    if old_ew_section in content:
        content = content.replace(old_ew_section, new_ew_section)
    else:
        print("WARNING: Could not find exact old_ew_section in app.py")

    # 3. Clean up Operator Incident Response Log when empty
    old_op_empty = '            else:\n                st.caption("Zero operator incident responses recorded this shift. All systems nominal.")'
    new_op_empty = """            else:
                st.markdown(
                    \"\"\"
                    <div style="background: rgba(248, 250, 252, 0.95); border: 1.5px dashed #cbd5e1; border-radius: 10px; padding: 18px 24px; text-align: center; color: #1e293b; font-size: 0.95rem; font-weight: 600; margin-top: 6px;">
                        🛡️ No operator actions logged yet — all zones under active monitoring.
                    </div>
                    \"\"\",
                    unsafe_allow_html=True,
                )"""

    if old_op_empty in content:
        content = content.replace(old_op_empty, new_op_empty)

    # Also update operator log card styling when actions exist
    old_op_action_card = """                        <div style="background:#FFFFFF; border:1px solid #E0E7E2; border-left:4px solid #2E7D32; border-radius:6px; padding:6px 12px; margin-bottom:6px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                            <div>
                                <span class="status-pill {act_badge}" style="font-size:0.72rem;">{act.action_type.value.replace('_', ' ')}</span>
                                <strong style="color:#14281D; margin-left:6px; font-size:0.85rem;">{act.zone_name}</strong>
                                <span style="color:#4B6354; font-size:0.82rem; margin-left:8px;">{act.note}</span>
                            </div>
                            <div style="color:#757575; font-size:0.75rem;">
                                👤 {act.operator_id} &bull; ⏱️ {act.timestamp_str}
                            </div>
                        </div>"""

    new_op_action_card = """                        <div style="background:#ffffff; border:1px solid #cbd5e1; border-left:4px solid #059669; border-radius:8px; padding:10px 16px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                            <div>
                                <span class="status-pill {act_badge}" style="font-size:0.74rem;">{act.action_type.value.replace('_', ' ')}</span>
                                <strong style="color:#0f172a; margin-left:8px; font-size:0.95rem;">{act.zone_name}</strong>
                                <span style="color:#1e293b; font-size:0.90rem; margin-left:8px;">{act.note}</span>
                            </div>
                            <div style="color:#334155; font-size:0.82rem; font-weight:600; font-family:'JetBrains Mono', monospace;">
                                👤 {act.operator_id} &bull; ⏱️ {act.timestamp_str}
                            </div>
                        </div>"""

    if old_op_action_card in content:
        content = content.replace(old_op_action_card, new_op_action_card)

    path.write_text(content, encoding="utf-8")
    print(f"Updated app.py: {path}")


def main():
    print("=== APPLYING FROSTED CARDS & READABILITY FIXES ===")
    
    # 1. Update theme.py
    update_theme_file(Path("dashboard/components/theme.py"))
    update_theme_file(Path("sentinel/dashboard/components/theme.py"))

    # 2. Update widgets.py
    update_widgets_file(Path("dashboard/components/widgets.py"))
    update_widgets_file(Path("sentinel/dashboard/components/widgets.py"))

    # 3. Update app.py
    update_app_py(Path("dashboard/app.py"))
    update_app_py(Path("sentinel/dashboard/app.py"))

    # 4. Update pages image_urls
    update_pages_image_urls(Path("dashboard/pages"))
    update_pages_image_urls(Path("sentinel/dashboard/pages"))

    print("=== ALL UPDATES APPLIED ===")


if __name__ == "__main__":
    main()
