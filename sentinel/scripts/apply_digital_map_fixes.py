"""
Script to apply digital map, GPS coordinate normalization, Folium rendering,
and import safety fixes to the SENTINEL codebase.
"""

import sys
import math
from pathlib import Path


def update_map_renderer(path: Path):
    content = path.read_text(encoding="utf-8")

    # Add normalize coordinate helper function right above MapRenderer
    helper_code = '''
def normalize_coordinate(pt: Any, center_lat: float = 12.9716, center_lon: float = 77.5946) -> Optional[Tuple[float, float]]:
    """Safely validate and normalize (lat, lon) coordinates, detecting inverted (lon, lat) inputs and NaN/None."""
    if pt is None:
        return None
    try:
        if isinstance(pt, (list, tuple)) and len(pt) >= 2:
            p0 = float(pt[0])
            p1 = float(pt[1])
        else:
            return None
    except (ValueError, TypeError):
        return None

    if math.isnan(p0) or math.isnan(p1) or math.isinf(p0) or math.isinf(p1):
        return None

    # Detect inverted (lon, lat) vs (lat, lon) using proximity to venue center anchor
    dist_normal = abs(p0 - center_lat) + abs(p1 - center_lon)
    dist_swapped = abs(p1 - center_lat) + abs(p0 - center_lon)

    if dist_swapped < dist_normal and (abs(p1) <= 90.0 and abs(p0) <= 180.0):
        return (p1, p0)
    if abs(p0) <= 90.0 and abs(p1) <= 180.0:
        return (p0, p1)
    if abs(p1) <= 90.0 and abs(p0) <= 180.0:
        return (p1, p0)
    return (p0, p1)
'''

    if "def normalize_coordinate" not in content:
        content = content.replace("class MapRenderer:", helper_code + "\n\nclass MapRenderer:")

    # Update render_folium_map return statement to use get_root().render()
    content = content.replace("return m._repr_html_()", "return m.get_root().render()")

    # Update add_zones_to_folium to use normalize_coordinate
    old_zone_locs = """            if gps_poly and len(gps_poly) >= 3:
                # Support both (lat, lon) and (lon, lat) inputs
                locations = []
                for pt in gps_poly:
                    # In GPS, lat is typically -90 to 90, lon is -180 to 180
                    p0, p1 = float(pt[0]), float(pt[1])
                    if abs(p0) <= 90.0 and abs(p1) <= 180.0:
                        locations.append((p0, p1))
                    else:
                        locations.append((p1, p0))"""

    new_zone_locs = """            if gps_poly and len(gps_poly) >= 3:
                locations = []
                for pt in gps_poly:
                    norm_pt = normalize_coordinate(pt, self.center_lat, self.center_lon)
                    if norm_pt is not None:
                        locations.append(norm_pt)
                if len(locations) < 3:
                    continue"""

    if old_zone_locs in content:
        content = content.replace(old_zone_locs, new_zone_locs)

    # Update drone marker normalization in add_drone_to_folium
    old_drone_pt = """    def add_drone_to_folium(
        self,
        map_obj: folium.Map,
        drone_lat: float,
        drone_lon: float,
        drone_alt_m: float = 32.4,
        heading_deg: float = 45.0,
    ) -> folium.Map:"""

    new_drone_pt = """    def add_drone_to_folium(
        self,
        map_obj: folium.Map,
        drone_lat: float,
        drone_lon: float,
        drone_alt_m: float = 32.4,
        heading_deg: float = 45.0,
    ) -> folium.Map:
        norm_d = normalize_coordinate((drone_lat, drone_lon), self.center_lat, self.center_lon)
        if norm_d is not None:
            drone_lat, drone_lon = norm_d
        else:
            drone_lat, drone_lon = self.center_lat, self.center_lon"""

    if old_drone_pt in content and "norm_d = normalize_coordinate" not in content:
        content = content.replace(old_drone_pt, new_drone_pt)

    # In render_plotly_vector_map, normalize coordinates
    old_plotly_coords = """                if gps_poly and len(gps_poly) >= 3:
                    z_lats = [float(p[0]) for p in gps_poly] + [float(gps_poly[0][0])]
                    z_lons = [float(p[1]) for p in gps_poly] + [float(gps_poly[0][1])]"""

    new_plotly_coords = """                if gps_poly and len(gps_poly) >= 3:
                    valid_pts = []
                    for p in gps_poly:
                        norm_p = normalize_coordinate(p, self.center_lat, self.center_lon)
                        if norm_p is not None:
                            valid_pts.append(norm_p)
                    if len(valid_pts) < 3:
                        continue
                    z_lats = [pt[0] for pt in valid_pts] + [valid_pts[0][0]]
                    z_lons = [pt[1] for pt in valid_pts] + [valid_pts[0][1]]"""

    if old_plotly_coords in content:
        content = content.replace(old_plotly_coords, new_plotly_coords)

    # Drone marker in plotly
    old_plotly_drone = """        d_lat = drone_lat if drone_lat is not None else self.center_lat
        d_lon = drone_lon if drone_lon is not None else self.center_lon"""

    new_plotly_drone = """        d_norm = normalize_coordinate((drone_lat, drone_lon), self.center_lat, self.center_lon)
        if d_norm is not None:
            d_lat, d_lon = d_norm
        else:
            d_lat, d_lon = self.center_lat, self.center_lon"""

    if old_plotly_drone in content:
        content = content.replace(old_plotly_drone, new_plotly_drone)

    path.write_text(content, encoding="utf-8")
    print(f"Updated MapRenderer: {path}")


def update_rules(path: Path):
    content = path.read_text(encoding="utf-8")

    # Update summarize_state_counts and filter_items_by_state to handle hasattr(it, 'get')
    old_summarize = """    for it in items:
        raw_val = str(it.get(state_key, it.get("risk_level", it.get("status", it.get("state", "SAFE"))))).upper().strip()"""

    new_summarize = """    for it in items:
        if hasattr(it, "get"):
            raw_val = str(it.get(state_key, it.get("risk_level", it.get("status", it.get("state", "SAFE"))))).upper().strip()
        else:
            raw_val = str(getattr(it, state_key, getattr(it, "risk_level", getattr(it, "status", getattr(it, "state", "SAFE"))))).upper().strip()"""

    if old_summarize in content:
        content = content.replace(old_summarize, new_summarize)

    old_filter = """    for it in items:
        raw_val = str(it.get(state_key, it.get("risk_level", it.get("status", it.get("state", "SAFE"))))).upper().strip()
        if target in raw_val:"""

    new_filter = """    for it in items:
        if hasattr(it, "get"):
            raw_val = str(it.get(state_key, it.get("risk_level", it.get("status", it.get("state", "SAFE"))))).upper().strip()
        else:
            raw_val = str(getattr(it, state_key, getattr(it, "risk_level", getattr(it, "status", getattr(it, "state", "SAFE"))))).upper().strip()
        if target in raw_val:"""

    if old_filter in content:
        content = content.replace(old_filter, new_filter)

    path.write_text(content, encoding="utf-8")
    print(f"Updated rules: {path}")


def update_digital_map_page(path: Path):
    content = path.read_text(encoding="utf-8")

    # Ensure path resolution at top of file
    path_setup = """import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)
"""

    if "_ws_root = Path(__file__)" not in content:
        content = path_setup + "\n" + content

    # Ensure safe risk.rules import
    old_risk_imp = """try:
    from app.risk.rules import (
        filter_items_by_state,
        summarize_state_counts,
        format_state_pill_html,
        get_state_presentation,
    )
except ImportError:
    from risk.rules import (
        filter_items_by_state,
        summarize_state_counts,
        format_state_pill_html,
        get_state_presentation,
    )"""

    new_risk_imp = """try:
    from app.risk.rules import (
        filter_items_by_state,
        summarize_state_counts,
        format_state_pill_html,
        get_state_presentation,
    )
except ImportError:
    try:
        from sentinel.app.risk.rules import (
            filter_items_by_state,
            summarize_state_counts,
            format_state_pill_html,
            get_state_presentation,
        )
    except ImportError:
        from risk.rules import (
            filter_items_by_state,
            summarize_state_counts,
            format_state_pill_html,
            get_state_presentation,
        )"""

    if old_risk_imp in content:
        content = content.replace(old_risk_imp, new_risk_imp)

    # In Custom GPS Anchor, shift zones relative to the custom anchor
    old_custom_zones = """        venue_radius = 150.0
        venue_heading = 45.0
        zones_data = VENUE_PRESETS["Bengaluru Kanteerava Arena"]["zones"]
        flows_data = VENUE_PRESETS["Bengaluru Kanteerava Arena"]["flows"]"""

    new_custom_zones = """        venue_radius = 150.0
        venue_heading = 45.0
        # Shift preset zones to center around custom GPS anchor
        base_zones = VENUE_PRESETS["Bengaluru Kanteerava Arena"]["zones"]
        base_flows = VENUE_PRESETS["Bengaluru Kanteerava Arena"]["flows"]
        delta_lat = venue_lat - 12.9716
        delta_lon = venue_lon - 77.5946
        shifted_zones = []
        for z in base_zones:
            z_c = dict(z)
            if "gps_polygon" in z_c:
                z_c["gps_polygon"] = [(p[0] + delta_lat, p[1] + delta_lon) for p in z_c["gps_polygon"]]
            shifted_zones.append(z_c)
        zones_data = shifted_zones
        shifted_flows = []
        for f in base_flows:
            f_c = dict(f)
            if "start_lat" in f_c and "end_lat" in f_c:
                f_c["start_lat"] += delta_lat
                f_c["start_lon"] += delta_lon
                f_c["end_lat"] += delta_lat
                f_c["end_lon"] += delta_lon
            shifted_flows.append(f_c)
        flows_data = shifted_flows"""

    if old_custom_zones in content:
        content = content.replace(old_custom_zones, new_custom_zones)

    path.write_text(content, encoding="utf-8")
    print(f"Updated digital_map page: {path}")


def update_app_py(path: Path):
    content = path.read_text(encoding="utf-8")

    # In get_cached_map_html, use get_root().render() with safe try/except
    old_cached_map = """@st.cache_data(show_spinner=False)
def get_cached_map_html():
    m = folium.Map(location=[12.9716, 77.5946], zoom_start=18, tiles="OpenStreetMap")
    folium.Marker(
        [12.9716, 77.5946],
        tooltip="SENTINEL Drone Alpha (Altitude: 32.4m)",
        icon=folium.Icon(color="green", icon="plane", prefix="fa"),
    ).add_to(m)

    north_gate = [(12.9720, 77.5942), (12.9720, 77.5950), (12.9717, 77.5950), (12.9717, 77.5942)]
    central_plaza = [(12.9716, 77.5943), (12.9716, 77.5949), (12.9712, 77.5949), (12.9712, 77.5943)]
    south_exit = [(12.9711, 77.5944), (12.9711, 77.5948), (12.9708, 77.5948), (12.9708, 77.5944)]

    folium.Polygon(locations=north_gate, color="#E65100", fill=True, fill_opacity=0.35, tooltip="North Gate (Warning: Density Surge)").add_to(m)
    folium.Polygon(locations=central_plaza, color="#2E7D32", fill=True, fill_opacity=0.3, tooltip="Central Plaza (Safe)").add_to(m)
    folium.Polygon(locations=south_exit, color="#C62828", fill=True, fill_opacity=0.4, tooltip="South Exit (Bottleneck Alert)").add_to(m)

    return m._repr_html_()"""

    new_cached_map = """@st.cache_data(show_spinner=False)
def get_cached_map_html():
    try:
        m = folium.Map(location=[12.9716, 77.5946], zoom_start=18, tiles="OpenStreetMap", prefer_canvas=True)
        folium.Marker(
            [12.9716, 77.5946],
            tooltip="SENTINEL Drone Alpha (Altitude: 32.4m)",
            icon=folium.Icon(color="green", icon="plane", prefix="fa"),
        ).add_to(m)

        north_gate = [(12.9720, 77.5942), (12.9720, 77.5950), (12.9717, 77.5950), (12.9717, 77.5942)]
        central_plaza = [(12.9716, 77.5943), (12.9716, 77.5949), (12.9712, 77.5949), (12.9712, 77.5943)]
        south_exit = [(12.9711, 77.5944), (12.9711, 77.5948), (12.9708, 77.5948), (12.9708, 77.5944)]

        folium.Polygon(locations=north_gate, color="#E65100", fill=True, fill_opacity=0.35, tooltip="North Gate (Warning: Density Surge)").add_to(m)
        folium.Polygon(locations=central_plaza, color="#2E7D32", fill=True, fill_opacity=0.3, tooltip="Central Plaza (Safe)").add_to(m)
        folium.Polygon(locations=south_exit, color="#C62828", fill=True, fill_opacity=0.4, tooltip="South Exit (Bottleneck Alert)").add_to(m)

        return m.get_root().render()
    except Exception as e:
        return f"<div style='padding:20px; text-align:center; color:#0f172a;'><b>Map Offline</b> ({e})</div>" """

    if old_cached_map in content:
        content = content.replace(old_cached_map, new_cached_map)

    path.write_text(content, encoding="utf-8")
    print(f"Updated app.py: {path}")


def main():
    print("=== APPLYING DIGITAL MAP & GPS TELEMETRY FIXES ===")
    
    update_map_renderer(Path("sentinel/app/mapping/map_renderer.py"))
    update_rules(Path("sentinel/app/risk/rules.py"))
    
    update_digital_map_page(Path("dashboard/pages/digital_map.py"))
    update_digital_map_page(Path("sentinel/dashboard/pages/digital_map.py"))
    
    update_app_py(Path("dashboard/app.py"))
    update_app_py(Path("sentinel/dashboard/app.py"))

    print("=== ALL FIXES APPLIED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
