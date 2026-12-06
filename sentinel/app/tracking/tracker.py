import time
import numpy as np
from typing import List, Optional, Tuple, Any
from loguru import logger

from app.tracking.models import (
    Track,
    TrackedPerson,
    TrackResult,
    TrackerConfig,
    TrackingContext,
)
from app.tracking.bytetrack import create_tracker
from app.tracking.validator import SecondStageValidator, ValidationConfig, ValidationReport
from app.tracking.reid import AppearanceReID, ReIDConfig, ReIDMatch
from app.detection.models import Detection, DetectionResult


class Tracker:
    """
    Second-Stage Tracking, Validation & Appearance Re-ID Engine for SENTINEL.
    Combines high-efficiency multi-object tracking (ByteTrack / pure NumPy fallback)
    with elevated surveillance camera geometric sanity checks, temporal validation, and Appearance Re-ID.
    """

    def __init__(self, config: Optional[TrackerConfig] = None):
        self.config = config or TrackerConfig()
        self.bytetracker = create_tracker(self.config)
        min_conf = getattr(self.config, "min_confidence", None)
        if min_conf is None:
            min_conf = min(0.06, getattr(self.config, "track_thresh", 0.06))
        self.validator = SecondStageValidator(
            ValidationConfig(
                min_hits=getattr(self.config, "min_hits", 1),
                min_box_area=getattr(self.config, "min_box_area", 10.0),
                max_box_area=getattr(self.config, "max_box_area", 250000.0),
                min_aspect_ratio=getattr(self.config, "min_aspect_ratio", 0.12),
                max_aspect_ratio=getattr(self.config, "max_aspect_ratio", 2.8),
                max_velocity_jump=getattr(self.config, "max_velocity_jump", 150.0),
                min_confidence=min_conf,
                enabled=getattr(self.config, "validation_enabled", True),
            )
        )
        self.reid = AppearanceReID(
            ReIDConfig(
                enabled=getattr(self.config, "reid_enabled", False),
                similarity_threshold=getattr(self.config, "reid_threshold", 0.65),
                ttl_frames=getattr(self.config, "reid_ttl_frames", 90),
                max_gallery_size=getattr(self.config, "reid_max_gallery_size", 200),
                model_path=getattr(self.config, "reid_model_path", None),
            )
        )
        self._is_initialized = False

    def initialize(self) -> bool:
        result = self.bytetracker.initialize()
        self.reid.initialize()
        self._is_initialized = True
        return result

    def update(
        self,
        detection_result: DetectionResult,
        context: Optional[TrackingContext] = None,
        frame: Optional[np.ndarray] = None,
    ) -> TrackResult:
        """
        Processes frame detections through multi-object tracking, second-stage validation,
        and optional Appearance Re-ID identity matching across temporary occlusions.
        Returns TrackResult with active tracks, verified validated_tracks, and Re-ID metrics.
        """
        if not self._is_initialized:
            self.initialize()

        if detection_result is None:
            detection_result = DetectionResult(detections=[])

        if context is None:
            context = TrackingContext(
                frame_number=getattr(detection_result, "frame_number", 0),
                timestamp=getattr(detection_result, "timestamp", time.time()),
                original_frame_shape=(
                    getattr(detection_result, "image_height", 1080) if getattr(detection_result, "image_height", 0) > 0 else 1080,
                    getattr(detection_result, "image_width", 1920) if getattr(detection_result, "image_width", 0) > 0 else 1920,
                ),
            )

        start_time = time.perf_counter()

        # Convert detections to tracker bounding box and score arrays
        detections, scores = self._detections_to_bytetrack(detection_result.detections)

        # Update tracker state
        active_tracks = self.bytetracker.update(detections, scores)

        # Convert raw tracker output to typed TrackedPerson instances
        tracks = self._bytetrack_to_tracks(active_tracks, detection_result)

        # Apply Second-Stage Scanning & Validation
        val_report: ValidationReport = self.validator.validate_tracks(tracks)

        f_num = getattr(context, "frame_number", 0)
        logger.debug(
            f"[TRACKING DIAGNOSTIC] Frame {f_num}: Dets={len(detection_result.detections)}, "
            f"Active tracks={len(tracks)}, Validated={len(val_report.validated_tracks)}, "
            f"Rejected={val_report.rejected_count}"
            f"{f' (Rejection breakdown: {val_report.rejection_breakdown})' if val_report.rejection_breakdown else ''}"
        )

        # Appearance Re-ID Identity Matching (if enabled)
        if self.reid.enabled:
            # 1. First transfer newly lost tracks to lost gallery for matching
            lost_tracker_tracks = getattr(self.bytetracker, "lost_tracks", [])
            for lt in lost_tracker_tracks:
                self.reid.register_lost_track(
                    track_id=lt.id,
                    bbox=lt.get_state().tolist(),
                    frame_number=context.frame_number,
                    timestamp=context.timestamp,
                )

            # 2. Extract appearance signatures & match candidates against lost gallery (if frame provided)
            if frame is not None:
                reid_updated = False
                for track in tracks:
                    if track.state == "active":
                        sig = self.reid.extract_from_frame(frame, track.bbox)
                        if sig is not None:
                            track.embedding = sig.tolist()
                            # If track is newly initialized (hits <= 1), check for re-entry match in lost gallery
                            if track.hits <= 1:
                                match = self.reid.match_candidate(
                                    candidate_sig=sig,
                                    candidate_bbox=track.bbox,
                                    current_frame=context.frame_number,
                                    current_timestamp=context.timestamp,
                                    candidate_track_id=track.track_id,
                                )
                                if match is not None:
                                    old_id = track.track_id
                                    track.track_id = match.old_track_id
                                    # Update underlying tracker ID to preserve identity across subsequent frames
                                    for bt in active_tracks:
                                        if getattr(bt, "id", None) == old_id:
                                            bt.id = match.old_track_id
                                    reid_updated = True

                            # Update active track signature gallery
                            self.reid.register_active_track(
                                track_id=track.track_id,
                                signature=sig,
                                bbox=track.bbox,
                                frame_number=context.frame_number,
                                timestamp=context.timestamp,
                            )

                # Re-validate if identities were updated
                if reid_updated:
                    val_report = self.validator.validate_tracks(tracks)

            # 3. Prune expired entries beyond TTL
            self.reid.prune_gallery(context.frame_number)

        processing_time_ms = (time.perf_counter() - start_time) * 1000.0

        return TrackResult(
            tracks=tracks,
            frame_number=context.frame_number,
            timestamp=context.timestamp,
            processing_time_ms=processing_time_ms,
            num_detections=len(detection_result.detections),
            rejected_count=val_report.rejected_count,
            validation_reasons=val_report.validation_reasons,
            reid_matches=self.reid.total_matches,
            gallery_size=self.reid.gallery_size,
            reid_events=[m.model_dump() for m in self.reid.match_history[-10:]],
        )

    def validate(self, tracks: List[TrackedPerson]) -> ValidationReport:
        """Directly run second-stage validation on a list of tracks."""
        return self.validator.validate_tracks(tracks)

    def get_validated_tracks(
        self,
        detection_result: DetectionResult,
        context: Optional[TrackingContext] = None,
        frame: Optional[np.ndarray] = None,
    ) -> List[TrackedPerson]:
        """Convenience method returning only tracks that passed second-stage validation."""
        result = self.update(detection_result, context, frame=frame)
        return result.validated_tracks

    def _detections_to_bytetrack(self, detections: List[Detection]) -> Tuple[np.ndarray, np.ndarray]:
        if not detections:
            return np.empty((0, 4), dtype=np.float32), np.empty((0,), dtype=np.float32)

        valid_boxes = []
        valid_scores = []
        for d in detections:
            if d is None or not hasattr(d, "bbox") or len(d.bbox) < 4:
                continue
            box = d.bbox[:4]
            try:
                b_floats = [float(b) for b in box]
                if any(np.isnan(b_floats)) or any(np.isinf(b_floats)):
                    continue
                valid_boxes.append(b_floats)
                valid_scores.append(float(getattr(d, "confidence", 1.0)))
            except (ValueError, TypeError):
                continue

        if not valid_boxes:
            return np.empty((0, 4), dtype=np.float32), np.empty((0,), dtype=np.float32)

        boxes = np.array(valid_boxes, dtype=np.float32)
        scores = np.array(valid_scores, dtype=np.float32)
        return boxes, scores

    def _bytetrack_to_tracks(self, bytetracks: List, detection_result: DetectionResult) -> List[TrackedPerson]:
        tracks = []
        for bt in bytetracks:
            if bt is None:
                continue
            bbox = bt.get_state()
            if bbox is None or len(bbox) < 4:
                continue
            history = bt.history[-30:] if hasattr(bt, "history") and bt.history else []
            bbox_history = [h.flatten().tolist() for h in history if hasattr(h, "flatten") and len(h.flatten()) >= 4]
            centroid_history = [
                [(h.flatten()[0] + h.flatten()[2]) / 2.0, (h.flatten()[1] + h.flatten()[3]) / 2.0]
                for h in history if hasattr(h, "flatten") and len(h.flatten()) >= 4
            ] if history else []

            conf_val = float(getattr(bt, "confidence", 1.0))
            track = TrackedPerson(
                track_id=int(bt.id),
                bbox=[float(b) for b in bbox[:4]],
                confidence=conf_val,
                class_id=0,
                class_name="person",
                age=int(getattr(bt, "age", 0)),
                hits=int(getattr(bt, "hits", 1)),
                time_since_update=int(getattr(bt, "time_since_update", 0)),
                state=str(getattr(bt, "state", "active")),
                bbox_history=bbox_history,
                centroid_history=centroid_history,
            )
            tracks.append(track)
        return tracks

    def reset(self):
        self.bytetracker.reset()
        self.reid.reset()


def create_tracker_wrapper(config: Optional[TrackerConfig] = None) -> Tracker:
    if config is None:
        config = TrackerConfig()
    return Tracker(config)
