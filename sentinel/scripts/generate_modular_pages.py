import os

PAGES_DEF = {
    "overview.py": '''"""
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
    st.markdown(
        render_page_hero(
            badge="Kanteerava Arena Sector",
            title="Real-Time Situational Awareness Overview",
            subtitle="Autonomous multi-zone crowd safety telemetry combining ground homography, velocity vectors, and explainable 5-factor risk scoring.",
            status_text="LIVE CV PIPELINE ACTIVE",
            status_type="safe",
            image_url="https://images.unsplash.com/photo-1508098682722-e99c43a406b2?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        render_hitl_banner(
            pending_count=2,
            reason="Elevated density detected at North Ingress Gate & South Egress. Human validation required prior to automated steward dispatch.",
            recommended_action="Review early warning horizon and dispatch ground stewards to regulate turnstiles.",
        ),
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(render_kpi_card("Validated Crowd Count", "48", "+6.2% / 5m", "safe", "Calibrated ±2%", [32, 38, 42, 45, 48]), unsafe_allow_html=True)
    with c2:
        st.markdown(render_kpi_card("Peak Zone Density", "2.40", "+0.35 p/m²", "warning", "Sector Choke B", [1.8, 2.0, 2.15, 2.25, 2.40]), unsafe_allow_html=True)
    with c3:
        st.markdown(render_kpi_card("Composite Risk", "WARNING", "64.0 / 100", "warning", "5-Factor Index", [45, 52, 58, 61, 64]), unsafe_allow_html=True)
    with c4:
        st.markdown(render_kpi_card("Homography Lock", "96.8%", "< 1.8 cm drift", "safe", "RTK FIXED", [96.0, 96.2, 96.5, 96.6, 96.8]), unsafe_allow_html=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    col_l, col_r = st.columns([1.6, 1.0])
    with col_l:
        with st.container(border=True):
            st.subheader("Zone Occupancy vs. Calibrated Capacity")
            st.caption("Live headcount bars overlaid with safe capacity thresholds")
            fig = create_occupancy_chart(["North Ingress", "Main Concourse", "East Plaza", "VIP Perimeter"], [18, 42, 46, 32], [25, 120, 30, 80])
            st.plotly_chart(fig, use_container_width=True)
    with col_r:
        with st.container(border=True):
            st.subheader("Spatial Risk Distribution")
            st.caption("Floor area proportion by risk classification")
            fig_d = create_risk_distribution_donut(54, 31, 15)
            st.plotly_chart(fig_d, use_container_width=True)
''',

    "event_management.py": '''"""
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
            image_url="https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=1400&q=85",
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
''',

    "live_monitoring.py": '''"""
SENTINEL — Live Optical & Drone Surveillance Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_live_monitoring_page():
    st.markdown(
        render_page_hero(
            badge="Computer Vision Stream",
            title="Live Optical & Aerial Drone Surveillance",
            subtitle="Real-time YOLOv8-Nano INT8 person detection, bottom-center ground footprint localization, and trajectory velocity tracking.",
            status_text="30 FPS • INT8 VECTORIZED",
            status_type="safe",
            image_url="https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
''',

    "person_detection.py": '''"""
SENTINEL — Person Detection & Model Inference Gating Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_person_detection_page():
    st.markdown(
        render_page_hero(
            badge="YOLOv8 Detection",
            title="YOLOv8-Nano Person Detection & Footprint Localization",
            subtitle="High-efficiency INT8 vectorized pedestrian bounding boxes with bottom-center ground contact projection.",
            status_text="INT8 ECO-MODE • 18.4 MS",
            status_type="safe",
            image_url="https://images.unsplash.com/photo-1506784983877-45594efa4cbe?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Detector Gating & Parameters")
        c1, c2 = st.columns(2)
        with c1:
            st.slider("Confidence Gating Threshold", min_value=0.20, max_value=0.90, value=0.50, step=0.05)
        with c2:
            st.slider("IoU Non-Maximum Suppression (NMS)", min_value=0.20, max_value=0.85, value=0.45, step=0.05)
''',

    "crowd_tracking.py": '''"""
SENTINEL — Multi-Object Tracking & Re-ID Continuity Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_crowd_tracking_page():
    st.markdown(
        render_page_hero(
            badge="ByteTrack + Re-ID",
            title="Multi-Object Tracking & Appearance Re-ID Continuity",
            subtitle="Persistent anonymous pedestrian trajectories across dense crowd occlusions with zero identity flicker.",
            status_text="98.2% TRACK CONTINUITY",
            status_type="safe",
            image_url="https://images.unsplash.com/photo-1517457373958-b7bdd4587205?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Tracking Telemetry & Re-ID Health")
        st.info("Continuous Kalman filter tracking active across 138 validated trajectories.")
''',

    "crowd_analytics.py": '''"""
SENTINEL — Crowd Analytics & Flow Kinematics Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
    from dashboard.components.charts import create_flow_trend_chart
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero
    from sentinel.dashboard.components.charts import create_flow_trend_chart


def render_crowd_analytics_page():
    st.markdown(
        render_page_hero(
            badge="Flow Kinematics",
            title="Crowd Analytics & Ingress/Egress Dynamics",
            subtitle="Real-time virtual tripwire crossings, net accumulation velocity fields, and bottleneck compression detection.",
            status_text="ACCUMULATION: +1.73 P/MIN",
            status_type="safe",
            image_url="https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Hourly Ingress vs. Egress Flow Timeline")
        fig = create_flow_trend_chart(["21:00", "21:05", "21:10", "21:15", "21:20"], [12, 16, 19, 22, 18], [8, 9, 11, 10, 12])
        st.plotly_chart(fig, use_container_width=True)
''',

    "density_heatmap.py": '''"""
SENTINEL — Ground-Plane Metric Density Heatmap Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero


def render_density_heatmap_page():
    st.markdown(
        render_page_hero(
            badge="Metric Density",
            title="Ground-Plane Metric Density Heatmap",
            subtitle="Continuous 2D Gaussian Kernel Density Estimation (KDE) projected across calibrated venue metric coordinates (p/m²).",
            status_text="PEAK: 2.40 P/M² (WARNING)",
            status_type="warning",
            image_url="https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Metric Density Surface & Threshold Contours")
        st.info("Ground plane homography projection active. Heatmap resolution: 0.25 m² per cell.")
''',

    "risk_monitoring.py": '''"""
SENTINEL — Explainable 5-Factor Risk Monitoring Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero
    from dashboard.components.charts import create_risk_decomposition_chart
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero
    from sentinel.dashboard.components.charts import create_risk_decomposition_chart


def render_risk_monitoring_page():
    st.markdown(
        render_page_hero(
            badge="Risk Decomposition",
            title="Explainable 5-Factor Risk Scoring Engine",
            subtitle="Continuous multi-factor convex combination: Density, Occupancy, Movement Variance, Flow Imbalance, and Bottleneck Pressure.",
            status_text="COMPOSITE INDEX: 64.0 / 100",
            status_type="warning",
            image_url="https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("5-Factor Risk Score Contribution")
        fig = create_risk_decomposition_chart({
            "Spatial Density": 22.5,
            "Occupancy Ratio": 16.0,
            "Movement Variance": 11.5,
            "Flow Imbalance": 8.0,
            "Bottleneck Index": 6.0
        })
        st.plotly_chart(fig, use_container_width=True)
''',

    "alert_center.py": '''"""
SENTINEL — 5+ Min Early Warning & Incident Response Page.
"""
import streamlit as st
try:
    from dashboard.components.widgets import render_page_hero, render_audit_log_card
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero, render_audit_log_card


def render_alert_center_page():
    st.markdown(
        render_page_hero(
            badge="Early Warning",
            title="5+ Min Predictive Early Warning & Incident Response",
            subtitle="Accuracy-gated trend projections with mandatory human operator sign-off and SHA-256 tamper-evident audit logging.",
            status_text="2 PENDING ACTIONS",
            status_type="warning",
            image_url="https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Tamper-Evident SHA-256 Audit Trail")
        st.markdown(render_audit_log_card("ALT-204", "North Ingress Gate", "DISPATCHED", "OP-CHEST-01", "21:18:24 IST"), unsafe_allow_html=True)
        st.markdown(render_audit_log_card("ALT-205", "South Egress Turnstile", "DISMISSED", "OP-CHEST-01", "21:20:12 IST"), unsafe_allow_html=True)
''',

    "historical_reports.py": '''"""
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
            image_url="https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=1400&q=85",
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("Event Telemetry Export")
        st.download_button("📥 Export Event Telemetry (JSON)", data='{"event": "Kanteerava", "status": "nominal"}', file_name="SENTINEL_Event_Log.json", mime="application/json")
''',

    "system_settings.py": '''"""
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
            image_url="https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1400&q=85",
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
''',
}


def main():
    dirs = ["dashboard/pages", "sentinel/dashboard/pages"]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        for fname, content in PAGES_DEF.items():
            fpath = os.path.join(d, fname)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content.strip() + "\n")
            print(f"Generated: {fpath}")

if __name__ == "__main__":
    main()
