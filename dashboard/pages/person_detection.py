import sys
from pathlib import Path

# Ensure project and sentinel roots are always on sys.path
_ws_root = Path(__file__).resolve().parent.parent.parent
_st_root = _ws_root / "sentinel"
for _p_dir in [str(_ws_root), str(_st_root)]:
    if _p_dir not in sys.path:
        sys.path.insert(0, _p_dir)

"""
SENTINEL — Person Detection & Model Inference Gating Page.
Provides interactive YOLOv8 person detection testing, parameter gating,
and bottom-center ground contact footprint localization.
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
from app.detection.yolo_detector import YOLOPersonDetector
from app.detection.detector import DetectionContext
from app.detection.models import DetectorConfig
from app.detection.visualization import draw_detection_result


@st.cache_resource
def _load_cached_detector(model_path: str) -> YOLOPersonDetector:
    """Cache YOLO detector instance across Streamlit reruns to eliminate reload latency."""
    cfg = DetectorConfig(
        model_path=model_path,
        confidence_threshold=0.18,
        iou_threshold=0.45,
        device="cpu",
        max_detections=1000,
        classes=[0],
        full_frame_imgsz=1280,
        enable_dense_slicing=True,
        enable_aerial_slicing=True,
        aerial_confidence=0.08,
        aerial_iou_threshold=0.45,
        aerial_tile_rows=4,
        aerial_tile_cols=6,
        aerial_overlap=0.28,
        slicing_trigger_max_detections=1000,
        min_aspect_ratio=0.12,
        max_aspect_ratio=2.80,
        use_soft_nms=True,
    )
    detector = YOLOPersonDetector(cfg)
    detector.load_model()
    return detector


def render_person_detection_page():
    """Render the full Person Detection & Footprint Localization testing interface."""
    st.markdown(
        render_page_hero(
            badge="YOLOv8 Detection",
            title="YOLOv8-Nano Person Detection & Footprint Localization",
            subtitle="High-efficiency INT8 vectorized pedestrian bounding boxes with bottom-center ground contact projection.",
            status_text="INT8 ECO-MODE • CPU OPTIMIZED",
            status_type="safe",
            image_url="crowd_drone.jpg",
        ),
        unsafe_allow_html=True,
    )

    # 1. Detector Gating & Specification Cards
    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        with st.container(border=True):
            st.subheader("⚙️ Detector Gating & Parameters")
            current_conf = float(st.session_state.get("detection_confidence", getattr(settings, "default_confidence_threshold", 0.18)))
            current_iou = float(st.session_state.get("detection_iou", getattr(settings, "default_iou_threshold", 0.45)))

            conf = st.slider(
                "Confidence Gating Threshold",
                min_value=0.05,
                max_value=0.95,
                value=max(0.05, min(0.95, current_conf)),
                step=0.05,
                key="det_page_conf_slider",
                help="Minimum confidence required for full-frame person candidates (lower values preserve occluded people in dense crowds).",
            )
            iou = st.slider(
                "IoU Non-Maximum Suppression (NMS)",
                min_value=0.10,
                max_value=0.85,
                value=current_iou,
                step=0.05,
                key="det_page_iou_slider",
                help="Soft-NMS IoU threshold for merging overlapping multi-scale boxes (0.45 preserves overlapping crowd members).",
            )
            aerial_slicing = st.toggle(
                "Multi-Scale Overlapping Slicing (Surveillance Camera View)",
                value=True,
                help="Enables multi-scale SAHI-style overlapping grids merged with Soft-NMS to detect distant and tightly clustered people.",
            )
            aerial_iou = st.slider(
                "Dense Crowd Soft-NMS IoU Threshold",
                min_value=0.30,
                max_value=0.85,
                value=0.45,
                step=0.05,
                help="Soft-NMS decay threshold across overlapping multi-scale tiles (0.45–0.55).",
            )
            st.session_state.detection_confidence = conf
            st.session_state.detection_iou = iou

    with c2:
        with st.container(border=True):
            st.subheader("🧠 Model Architecture & Hardware")
            model_path_str = str(settings.resolved_yolo_model_path)
            weights_name = Path(model_path_str).name
            st.markdown(
                f"""
                <div style="font-size: 0.85rem; line-height: 1.6; color: #334155;">
                    <div>• <b>Model:</b> Ultralytics YOLOv8n (Nano Surveillance)</div>
                    <div>• <b>Target Class:</b> COCO ID #0 (<code>person</code> only)</div>
                    <div>• <b>Weights File:</b> <code>{weights_name}</code> (6.55 MB)</div>
                    <div>• <b>Hardware Device:</b> CPU Vectorized Execution</div>
                    <div>• <b>Footprint Localization:</b> Ground contact point <code>(center_x, y2)</code></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # 2. Interactive Single-Frame Inference Benchmark
    with st.container(border=True):
        st.subheader("🎯 Real-Time Detection & Footprint Extraction Benchmark")

        # Discover available surveillance footage
        sample_candidates = []
        for search_dir in [
            settings.sample_videos_dir,
            Path("data/sample_videos"),
            Path("sentinel/data/sample_videos"),
            settings.base_dir / "data" / "dronecrowd" / "sample_clips",
            Path("sentinel/data/dronecrowd/sample_clips"),
        ]:
            if search_dir.exists():
                for vp in search_dir.rglob("*.mp4"):
                    if not any(s.name == vp.name for s in sample_candidates):
                        sample_candidates.append(vp)
        sample_candidates = sorted(sample_candidates, key=lambda p: p.name)
        if sample_candidates:
            sel_vid = st.selectbox(
                "Select Sample Surveillance Footage",
                [p.name for p in sample_candidates],
                key="det_page_video_selector",
            )
            video_path = str(next(p for p in sample_candidates if p.name == sel_vid))
        else:
            video_path = str(settings.sample_videos_dir / "demo_drone_crowd.mp4")

        if Path(video_path).exists():
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            total_frames = max(1, total_frames)
            fps_val = cap.get(cv2.CAP_PROP_FPS)
            fps = float(fps_val) if fps_val and fps_val > 0 else 30.0

            col_src1, col_src2 = st.columns([3, 1])
            with col_src1:
                frame_idx = st.slider("Select Video Frame to Inspect", min_value=0, max_value=total_frames - 1, value=min(5, total_frames - 1))
            with col_src2:
                show_foot = st.checkbox("Show Foot Contact Dots", value=True, help="Renders bottom-center ground plane projection dot (center_x, y2).")

            # Extract selected frame
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            cap.release()

            if ret and frame is not None:
                # Preview at 640px width while running multi-scale inference at up to 1280px width
                h, w = frame.shape[:2]
                target_w = 640
                scale = target_w / float(w)
                target_h = max(1, int(round(h * scale)))
                display_frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_AREA)

                inf_w = max(target_w, 1280)
                if w > inf_w:
                    inf_scale = float(inf_w) / float(w)
                    inf_frame = cv2.resize(frame, (inf_w, max(1, int(round(h * inf_scale)))), interpolation=cv2.INTER_AREA)
                else:
                    inf_frame = frame

                # Initialize and run detector with cached weights
                detector = _load_cached_detector(str(settings.resolved_yolo_model_path))
                detector.config.confidence_threshold = conf
                detector.config.iou_threshold = iou
                detector.config.enable_dense_slicing = aerial_slicing
                detector.config.enable_aerial_slicing = aerial_slicing
                detector.config.aerial_iou_threshold = aerial_iou
                detector.config.aerial_confidence = min(conf, 0.08)
                detector.config.slicing_trigger_max_detections = 1000

                det_ctx = DetectionContext(
                    frame_number=frame_idx,
                    timestamp=float(frame_idx) / float(fps),
                    original_frame_shape=(target_h, target_w),
                )

                t0 = time.perf_counter()
                det_result = detector.detect(inf_frame, det_ctx)
                proc_time_ms = (time.perf_counter() - t0) * 1000.0

                # Render annotations
                annotated = draw_detection_result(
                    display_frame,
                    det_result,
                    show_confidence=True,
                    show_class=False,
                    show_foot=show_foot,
                    show_center=False,
                    thickness=2,
                )
                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

                # Metrics row
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.metric("Detected People", f"{det_result.person_count} Persons")
                with m2:
                    st.metric("Inference Latency", f"{proc_time_ms:.1f} ms")
                with m3:
                    st.metric("Throughput", f"{1000.0 / max(proc_time_ms, 0.1):.1f} FPS")
                with m4:
                    mean_conf = np.mean([d.confidence for d in det_result.detections]) if det_result.count > 0 else 0.0
                    st.metric("Mean Confidence", f"{mean_conf * 100.0:.1f}%")

                raw_cnt = getattr(det_result, "raw_box_count", det_result.person_count)
                post_nms = getattr(det_result, "post_nms_count", det_result.person_count)
                slicing_active = getattr(det_result, "is_aerial_slicing", False)
                st.caption(
                    f"🔍 **Pipeline Diagnostic**: Raw Candidate Boxes: **{raw_cnt}** &bull; "
                    f"Post-NMS Filtered Boxes: **{post_nms}** &bull; "
                    f"Final Detected People: **{det_result.person_count}** "
                    f"(Dense-Crowd Slicing: **{'ACTIVE (Full + 4x6 Grid)' if slicing_active else 'OFF (Full-Frame)'}**)"
                )

                st.image(
                    annotated_rgb,
                    caption=f"YOLOv8n Inference • Frame {frame_idx}/{total_frames} • {det_result.person_count} Persons Detected ({proc_time_ms:.1f}ms)",
                    width="stretch",
                )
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
    render_person_detection_page()
