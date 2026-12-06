import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Second-Stage Scanning (Tracking & Validation) Page.
Provides interactive ByteTrack multi-object tracking, second-stage geometric
sanity checks, temporal confirmation, and Appearance Re-ID continuity testing.
"""

import time
import cv2
import numpy as np
import streamlit as st
from pathlib import Path

try:
    from dashboard.components.widgets import render_page_hero
except ImportError:
    from sentinel.dashboard.components.widgets import render_page_hero

from app.config import settings
from app.tracking.models import TrackerConfig, TrackingContext, TrackResult
from app.tracking.tracker import Tracker
from app.detection.yolo_detector import YOLOPersonDetector
from app.detection.models import DetectorConfig
from app.detection.detector import DetectionContext


@st.cache_resource
def _load_cached_detector(model_path: str) -> YOLOPersonDetector:
    """Cache YOLO detector instance across Streamlit reruns."""
    cfg = DetectorConfig(
        model_path=model_path,
        confidence_threshold=0.25,
        iou_threshold=0.55,
        device="cpu",
        classes=[0],
        enable_dense_slicing=True,
        enable_aerial_slicing=True,
        aerial_confidence=0.08,
        aerial_iou_threshold=0.65,
        aerial_tile_rows=4,
        aerial_tile_cols=6,
        slicing_trigger_max_detections=35,
    )
    detector = YOLOPersonDetector(cfg)
    detector.load_model()
    return detector


@st.cache_resource
def _load_cached_tracker(
    min_hits: int,
    min_box_area: float,
    max_aspect_ratio: float,
    max_velocity_jump: float,
    reid_enabled: bool,
    reid_threshold: float,
) -> Tracker:
    """Cache Tracker instance with configured validation and Re-ID parameters."""
    cfg = TrackerConfig(
        track_thresh=0.10,
        match_thresh=0.25,
        min_hits=min_hits,
        min_box_area=min_box_area,
        max_aspect_ratio=max_aspect_ratio,
        max_velocity_jump=max_velocity_jump,
        reid_enabled=reid_enabled,
        reid_threshold=reid_threshold,
        reid_ttl_frames=90,
        min_confidence=0.08,
    )
    tracker = Tracker(cfg)
    tracker.initialize()
    return tracker


def render_crowd_tracking_page():
    """Render the Second-Stage Scanning, Tracking & Validation interface."""
    st.markdown(
        render_page_hero(
            badge="Second-Stage Tracking",
            title="Multi-Object Tracking & Second-Stage Validation",
            subtitle="Kalman filter trajectory association, 5-factor candidate validation gating, and appearance Re-ID continuity.",
            status_text="170+ FPS • CPU VECTORIZED",
            status_type="safe",
            image_url="crowd_transit.jpg",
        ),
        unsafe_allow_html=True,
    )

    # 1. Parameter Controls & Architecture Overview
    col_cfg1, col_cfg2 = st.columns([1, 1], gap="medium")

    with col_cfg1:
        with st.container(border=True):
            st.subheader("⚙️ Tracking & Validation Gating")
            c_a, c_b = st.columns(2)
            with c_a:
                min_hits = st.slider(
                    "Temporal Confirmation (Hits)",
                    min_value=1,
                    max_value=6,
                    value=2,
                    help="Consecutive detections required before a track candidate is promoted to validated.",
                )
                min_area = st.slider(
                    "Min Box Area (px²)",
                    min_value=5.0,
                    max_value=50.0,
                    value=12.0,
                    step=1.0,
                    help="Rejects tiny dust or noise bounding boxes while keeping distant elevated pedestrians.",
                )
            with c_b:
                max_aspect = st.slider(
                    "Max Aspect Ratio (w/h)",
                    min_value=1.5,
                    max_value=4.0,
                    value=2.2,
                    step=0.1,
                    help="Rejects wide horizontal structures, barriers, or railings in elevated surveillance camera views.",
                )
                max_jump = st.slider(
                    "Velocity Jump Gate (px/frame)",
                    min_value=50.0,
                    max_value=250.0,
                    value=150.0,
                    step=10.0,
                    help="Rejects sudden teleportation / motion outlier jumps.",
                )

            reid_on = st.checkbox(
                "Enable Appearance Re-ID Continuity",
                value=True,
                help="Maintains multi-stripe HSV+Lab appearance signature gallery to stitch lost identities across occlusions.",
            )
            reid_thresh = st.slider(
                "Re-ID Cosine Threshold",
                min_value=0.50,
                max_value=0.90,
                value=0.65,
                step=0.05,
                disabled=not reid_on,
            )

    with col_cfg2:
        with st.container(border=True):
            st.subheader("🧠 Second-Stage Validation Pipeline")
            st.markdown(
                """
                <div style="font-size: 0.85rem; line-height: 1.6; color: #334155;">
                    <div>• <b>Primary Tracker:</b> ByteTrack with Kalman Box Filters & Hungarian IoU matching</div>
                    <div>• <b>Failover Engine:</b> Zero-dependency pure-NumPy Constant Velocity Tracker</div>
                    <div>• <b>5-Factor Filter:</b> <code>min_box_area</code> • <code>aspect_ratio</code> • <code>min_hits</code> • <code>velocity_jump</code> • <code>min_conf</code></div>
                    <div>• <b>Appearance Re-ID:</b> 150-dim HSV+Lab+Sobel texture L2-normalized feature vectors</div>
                    <div>• <b>Gallery TTL:</b> 90 frames (~3 sec @ 30 FPS) with Exponential Moving Average (EMA)</div>
                    <div>• <b>Output Exposure:</b> <code>tracks.validated_tracks</code> guarantees clean inputs for density & risk engines</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # 2. Interactive Video Tracking Benchmark
    with st.container(border=True):
        st.subheader("🎯 Real-Time Surveillance Camera Tracking Benchmark")

        # Discover demo video
        video_path = str(settings.sample_videos_dir / "demo_drone_crowd.mp4")
        if not Path(video_path).exists():
            alt_path = Path("sentinel/data/sample_videos/demo_drone_crowd.mp4")
            if alt_path.exists():
                video_path = str(alt_path)

        if Path(video_path).exists():
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            total_frames = max(1, total_frames)
            fps_val = cap.get(cv2.CAP_PROP_FPS)
            fps = float(fps_val) if fps_val and fps_val > 0 else 30.0

            c_ctrl1, c_ctrl2, c_ctrl3 = st.columns([2, 1, 1])
            with c_ctrl1:
                frame_idx = st.slider("Select Surveillance Video Frame", min_value=0, max_value=total_frames - 1, value=min(8, total_frames - 1))
            with c_ctrl2:
                show_foot = st.checkbox("Show Foot Contact Dots", value=True)
                show_vel = st.checkbox("Show Velocity Vectors", value=True)
            with c_ctrl3:
                show_trails = st.checkbox("Show Trajectory Trails", value=True)
                only_validated = st.checkbox("Filter Unvalidated Candidates", value=False)

            # Warm tracker over frames up to frame_idx to establish realistic track histories
            tracker = _load_cached_tracker(
                min_hits=min_hits,
                min_box_area=min_area,
                max_aspect_ratio=max_aspect,
                max_velocity_jump=max_jump,
                reid_enabled=reid_on,
                reid_threshold=reid_thresh,
            )
            tracker.reset()

            detector = _load_cached_detector(str(settings.resolved_yolo_model_path))

            # Run a small sequence of warmup frames leading to target frame
            start_f = max(0, frame_idx - 6)
            cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)

            curr_frame = None
            t_res = None
            proc_track_ms = 0.0

            for f_i in range(start_f, frame_idx + 1):
                ret, f = cap.read()
                if not ret or f is None:
                    break
                curr_frame = f
                h, w = f.shape[:2]
                target_w = 640
                scaled_h = int(h * (target_w / float(w)))
                scaled_f = cv2.resize(f, (target_w, scaled_h), interpolation=cv2.INTER_AREA)

                det_ctx = DetectionContext(frame_number=f_i, original_frame_shape=(scaled_h, target_w))
                dets = detector.detect(scaled_f, det_ctx)

                t0 = time.perf_counter()
                t_ctx = TrackingContext(frame_number=f_i, timestamp=float(f_i) / float(fps), original_frame_shape=(scaled_h, target_w))
                t_res = tracker.update(dets, t_ctx, frame=scaled_f)
                if f_i == frame_idx:
                    proc_track_ms = (time.perf_counter() - t0) * 1000.0

            cap.release()

            if curr_frame is not None and t_res is not None:
                # Render tracking visualization on final frame
                vis_frame = scaled_f.copy()

                tracks_to_show = t_res.validated_tracks if only_validated else t_res.tracks

                # Color definitions
                COLOR_VALIDATED = (16, 185, 129)   # Emerald green
                COLOR_CANDIDATE = (234, 179, 8)    # Amber yellow
                COLOR_FOOT = (59, 130, 246)        # Blue dot
                COLOR_VEL = (239, 68, 68)          # Red arrow

                for trk in tracks_to_show:
                    bx = [int(round(b)) for b in trk.bbox[:4]]
                    is_val = getattr(trk, "is_validated", False)
                    box_color = COLOR_VALIDATED if is_val else COLOR_CANDIDATE

                    # Bounding Box
                    cv2.rectangle(vis_frame, (bx[0], bx[1]), (bx[2], bx[3]), box_color, 2)

                    # ID & Status Label
                    status_lbl = f"#{trk.track_id}" + (" [VAL]" if is_val else f" [CAND:{trk.hits}]")
                    cv2.rectangle(vis_frame, (bx[0], max(0, bx[1] - 18)), (bx[0] + len(status_lbl) * 8 + 6, bx[1]), box_color, -1)
                    cv2.putText(vis_frame, status_lbl, (bx[0] + 3, max(12, bx[1] - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 255, 255), 1, cv2.LINE_AA)

                    # Foot ground contact point
                    if show_foot:
                        fx, fy = int(round(trk.foot_xy[0])), int(round(trk.foot_xy[1]))
                        cv2.circle(vis_frame, (fx, fy), 4, COLOR_FOOT, -1)

                    # Trajectory Trails
                    if show_trails and hasattr(trk, "centroid_history") and len(trk.centroid_history) >= 2:
                        pts = np.array([[int(round(pt[0])), int(round(pt[1]))] for pt in trk.centroid_history[-15:]], np.int32)
                        pts = pts.reshape((-1, 1, 2))
                        cv2.polylines(vis_frame, [pts], False, box_color, 1, cv2.LINE_AA)

                    # Velocity vector
                    if show_vel and hasattr(trk, "centroid_history") and len(trk.centroid_history) >= 2:
                        cx, cy = int(round(trk.center_xy[0])), int(round(trk.center_xy[1]))
                        vx, vy = trk.velocity_xy
                        # Scale velocity for visualization
                        arrow_len = min(40.0, float(np.hypot(vx, vy)) * 0.05)
                        if arrow_len > 2.0:
                            heading = trk.heading_deg
                            rad = np.radians(heading)
                            tip_x = int(round(cx + arrow_len * np.cos(rad)))
                            tip_y = int(round(cy + arrow_len * np.sin(rad)))
                            cv2.arrowedLine(vis_frame, (cx, cy), (tip_x, tip_y), COLOR_VEL, 2, tipLength=0.35)

                vis_rgb = cv2.cvtColor(vis_frame, cv2.COLOR_BGR2RGB)

                # Metric KPIs
                m1, m2, m3, m4, m5 = st.columns(5)
                with m1:
                    st.metric("Total Detections", f"{t_res.num_detections}")
                with m2:
                    st.metric("Active Tracks", f"{len(t_res.tracks)}")
                with m3:
                    st.metric("Validated Pedestrians", f"{len(t_res.validated_tracks)}")
                with m4:
                    st.metric("Filtered Candidates", f"{t_res.rejected_count}")
                with m5:
                    st.metric("Track Latency", f"{proc_track_ms:.2f} ms", f"{1000.0/max(proc_track_ms, 0.1):.0f} FPS")

                # Annotated Image
                st.image(
                    vis_rgb,
                    caption=f"Second-Stage Tracking & Validation • Frame {frame_idx}/{total_frames} • {len(t_res.validated_tracks)} Validated Tracks • Latency {proc_track_ms:.2f}ms",
                    width="stretch",
                )

                # Diagnostic details
                if t_res.validation_reasons:
                    with st.expander("🔍 Filtered Candidates Diagnostic Breakdown", expanded=False):
                        diag_rows = []
                        for tid, rsn in t_res.validation_reasons.items():
                            diag_rows.append({"Track ID": f"#{tid}", "Status": "Filtered Candidate", "Rejection Reason": rsn})
                        st.table(diag_rows)

                # Re-ID Events
                if reid_on and t_res.reid_matches > 0:
                    st.success(f"✨ Appearance Re-ID successfully stitched {t_res.reid_matches} identity across occlusions!")
            else:
                st.warning("Unable to read selected frame from surveillance video.")
        else:
            st.info("Demo surveillance video not found at default sample path.")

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
    render_crowd_tracking_page()
