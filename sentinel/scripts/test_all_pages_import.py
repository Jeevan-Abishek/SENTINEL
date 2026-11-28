"""
SENTINEL — Comprehensive Streamlit Dashboard & Modular Pages Verification Suite.
Validates:
1. AST Compilation across all files in dashboard/ and sentinel/dashboard/.
2. Import integrity of all dashboard pages, components, and services.
3. AppTest headless multi-page navigation across all primary command views in dashboard/app.py.
4. AppTest direct execution across all 13 modular pages in dashboard/pages/.
"""

import sys
import os
import py_compile
from pathlib import Path

# Setup paths
_root = Path(__file__).resolve().parent.parent.parent
_sentinel = _root / "sentinel"
for p in [str(_root), str(_sentinel)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from streamlit.testing.v1 import AppTest


def test_compilation():
    print("\n[STEP 1/4] Auditing python compilation across dashboard/ directories...")
    checked = 0
    for base in ["dashboard", "sentinel/dashboard"]:
        for root, _, files in os.walk(base):
            for f in files:
                if f.endswith(".py"):
                    fpath = os.path.join(root, f)
                    py_compile.compile(fpath, doraise=True)
                    checked += 1
    print(f"  ✓ All {checked} dashboard Python files compiled cleanly with 0 syntax errors.")


def test_imports():
    print("\n[STEP 2/4] Testing module import integrity across all dashboard components...")
    modules = [
        "dashboard.app",
        "dashboard.components.theme",
        "dashboard.components.widgets",
        "dashboard.components.charts",
        "dashboard.components.map",
        "dashboard.services.api_client",
        "dashboard.services.websocket_client",
        "dashboard.pages.alert_center",
        "dashboard.pages.crowd_analytics",
        "dashboard.pages.crowd_tracking",
        "dashboard.pages.density_heatmap",
        "dashboard.pages.digital_map",
        "dashboard.pages.event_management",
        "dashboard.pages.historical_reports",
        "dashboard.pages.live_monitoring",
        "dashboard.pages.overview",
        "dashboard.pages.person_detection",
        "dashboard.pages.risk_monitoring",
        "dashboard.pages.system_settings",
        "dashboard.pages.zone_management",
    ]
    for mod in modules:
        __import__(mod)
        print(f"  ✓ {mod} imported successfully.")


def test_app_navigation():
    print("\n[STEP 3/4] Testing interactive page navigation in dashboard/app.py...")
    nav_pages = [
        "Overview",
        "Live Monitoring",
        "Digital Map",
        "Zone Management",
        "Crowd Analytics",
        "Risk & Alerts",
        "System Settings",
    ]
    app_path = str(_root / "dashboard" / "app.py")
    for p in nav_pages:
        at = AppTest.from_file(app_path, default_timeout=30)
        at.session_state["active_page"] = p
        at.run(timeout=30)
        assert not at.exception, f"Exception on app page {p}: {[e.message for e in at.exception]}"
        print(f"  ✓ App page '{p}' rendered cleanly: Markdown={len(at.markdown)}, Buttons={len(at.button)}")


def test_modular_pages_direct():
    print("\n[STEP 4/4] Testing direct standalone execution for all 13 pages in dashboard/pages/...")
    pages = [
        "alert_center.py",
        "crowd_analytics.py",
        "crowd_tracking.py",
        "density_heatmap.py",
        "digital_map.py",
        "event_management.py",
        "historical_reports.py",
        "live_monitoring.py",
        "overview.py",
        "person_detection.py",
        "risk_monitoring.py",
        "system_settings.py",
        "zone_management.py",
    ]
    for page in pages:
        fpath = str(_root / "dashboard" / "pages" / page)
        at = AppTest.from_file(fpath, default_timeout=30)
        at.run(timeout=30)
        assert not at.exception, f"Exception on direct page {page}: {[e.message for e in at.exception]}"
        print(f"  ✓ Direct page '{page}' rendered cleanly: Markdown={len(at.markdown)}, Buttons={len(at.button)}")


if __name__ == "__main__":
    print("=" * 80)
    print("SENTINEL STREAMLIT DASHBOARD & MODULAR PAGES VERIFICATION SUITE")
    print("=" * 80)
    test_compilation()
    test_imports()
    test_app_navigation()
    test_modular_pages_direct()
    print("=" * 80)
    print("ALL STREAMLIT DASHBOARD & MODULAR PAGE CHECKS PASSED SUCCESSFULLY (100% PASS)")
    print("=" * 80)
