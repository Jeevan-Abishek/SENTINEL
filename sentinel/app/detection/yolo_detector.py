"""
SENTINEL — Fast, Clean, and Lightweight YOLO Person Detection Module.

Strictly optimized for low-RAM Windows CPU environments (~145 MB footprint target).
Provides:
1. High-accuracy person detection using Ultralytics YOLOv8n CPU weights.
2. Person-only filtering (classes=[0]) to speed up CPU Non-Maximum Suppression (NMS).
3. Clean bounding box coordinate mapping back to original camera dimensions when
   preprocessing resized or letterboxed the frame.
4. Robust error handling for missing weights, empty frames, and inference timeouts.
"""

import time
from pathlib import Path
from typing import Optional, List
import numpy as np
import cv2
from loguru import logger

from app.detection.detector import (
    BaseDetector,
    DetectionError,
    ModelLoadError,
    InferenceError,
    DetectionContext,
)
from app.detection.models import (
    Detection,
    DetectionResult,
    FrameDetections,
    DetectorConfig,
    ModelInfo,
)
from app.config import settings


class YOLODetector(BaseDetector):
    """Ultralytics YOLO person detector optimized for real-time drone surveillance on CPU."""

    def __init__(self, config: Optional[DetectorConfig] = None):
        if config is None:
            config = DetectorConfig(
                model_path=str(settings.resolved_yolo_model_path),
                confidence_threshold=settings.default_confidence_threshold,
                iou_threshold=settings.default_iou_threshold,
                device="cpu",
                half_precision=False,
                classes=[0],
            )
        super().__init__(config)
        self._model = None
        self._class_names = {}

    def load_model(self) -> bool:
        """Loads Ultralytics YOLO model with robust weight discovery and CPU optimization."""
        try:
            from ultralytics import YOLO

            model_path = Path(self.config.model_path)
            target_name = model_path.name

            candidate_paths = [
                model_path,
                settings.models_dir / target_name,
                settings.base_dir / target_name,
                settings.base_dir / "data" / "models" / target_name,
                Path("sentinel/data/models") / target_name,
                Path("sentinel") / target_name,
                Path("data/models") / target_name,
                Path(target_name),
            ]

            # If default or common YOLO weights were requested, search all known locations
            if target_name in ("yolov8n.pt", "yolov8.pt", "yolo.pt", "") or not target_name:
                candidate_paths.insert(1, settings.resolved_yolo_model_path)
                candidate_paths.append(settings.models_dir / "yolov8n.pt")
                candidate_paths.append(settings.base_dir / "yolov8n.pt")
                candidate_paths.append(Path("sentinel/data/models/yolov8n.pt"))
                candidate_paths.append(Path("sentinel/yolov8n.pt"))
                candidate_paths.append(Path("data/models/yolov8n.pt"))
                candidate_paths.append(Path("yolov8n.pt"))

            resolved_path = None
            for cp in candidate_paths:
                if cp and cp.exists() and cp.is_file():
                    resolved_path = cp.resolve()
                    break

            if resolved_path is None:
                logger.error(f"Model file not found: {model_path}")
                logger.info("Download model weights from: https://github.com/ultralytics/assets/releases")
                return False

            logger.info(f"Loading YOLO model from: {resolved_path}")
            self._model = YOLO(str(resolved_path))

            # Strictly enforce CPU device to avoid Windows CUDA driver crashes
            target_device = self.config.device if self.config.device in ("cpu", "cuda", "mps") else "cpu"
            self._model.to(target_device)

            if self.config.half_precision and target_device != "cpu":
                self._model.model.half()

            self._class_names = self._model.names or {0: "person"}
            logger.info(f"YOLO model ready on {target_device} (classes: {len(self._class_names)})")

            self._model_info = ModelInfo(
                name=resolved_path.stem,
                path=str(resolved_path),
                input_size=(self.config.input_width, self.config.input_height),
                num_classes=len(self._class_names),
                class_names=self._class_names,
                device=target_device,
                half_precision=self.config.half_precision,
            )

            self._is_loaded = True
            return True

        except ImportError:
            logger.error("Ultralytics not installed. Install with: pip install ultralytics")
            raise ModelLoadError("Ultralytics package not found")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise ModelLoadError(f"Model loading failed: {e}")

    def detect(self, frame: np.ndarray, context: Optional[DetectionContext] = None) -> DetectionResult:
        """Executes YOLO inference with person-only filtering and box coordinate mapping."""
        if not self._is_loaded or self._model is None:
            raise InferenceError("Model not loaded. Call load_model() first.")

        # Handle None frame safely without crashing
        if frame is None:
            orig_h, orig_w = (context.original_frame_shape if (context and context.original_frame_shape != (0, 0)) else (0, 0))
            return DetectionResult(
                detections=[],
                frame_number=context.frame_number if context else 0,
                timestamp=context.timestamp if context else 0.0,
                processing_time_ms=0.0,
                model_name=self._model_info.name if self._model_info else "yolov8n",
                image_width=orig_w,
                image_height=orig_h,
                orig_width=orig_w,
                orig_height=orig_h,
                scale_x=context.scale_x if context else 1.0,
                scale_y=context.scale_y if context else 1.0,
                pad_left=context.pad_left if context else 0,
                pad_top=context.pad_top if context else 0,
            )

        if not isinstance(frame, np.ndarray):
            raise InferenceError(f"Frame must be np.ndarray, got {type(frame).__name__}")

        if frame.size == 0:
            orig_h, orig_w = (context.original_frame_shape if (context and context.original_frame_shape != (0, 0)) else (0, 0))
            return DetectionResult(
                detections=[],
                frame_number=context.frame_number if context else 0,
                timestamp=context.timestamp if context else 0.0,
                processing_time_ms=0.0,
                model_name=self._model_info.name if self._model_info else "yolov8n",
                image_width=orig_w,
                image_height=orig_h,
                orig_width=orig_w,
                orig_height=orig_h,
                scale_x=context.scale_x if context else 1.0,
                scale_y=context.scale_y if context else 1.0,
                pad_left=context.pad_left if context else 0,
                pad_top=context.pad_top if context else 0,
            )

        if frame.ndim not in (2, 3):
            raise InferenceError(f"Frame must have 2 or 3 dimensions, got {frame.ndim}")

        h, w = frame.shape[:2]
        if h <= 0 or w <= 0:
            orig_h, orig_w = (context.original_frame_shape if (context and context.original_frame_shape != (0, 0)) else (0, 0))
            return DetectionResult(
                detections=[],
                frame_number=context.frame_number if context else 0,
                timestamp=context.timestamp if context else 0.0,
                processing_time_ms=0.0,
                model_name=self._model_info.name if self._model_info else "yolov8n",
                image_width=orig_w,
                image_height=orig_h,
                orig_width=orig_w,
                orig_height=orig_h,
                scale_x=context.scale_x if context else 1.0,
                scale_y=context.scale_y if context else 1.0,
                pad_left=context.pad_left if context else 0,
                pad_top=context.pad_top if context else 0,
            )

        # Standardize non-3-channel frames (2D grayscale, 1-channel, 4-channel BGRA)
        inf_frame = frame
        if inf_frame.ndim == 2:
            inf_frame = cv2.cvtColor(inf_frame, cv2.COLOR_GRAY2BGR)
        elif inf_frame.ndim == 3:
            if inf_frame.shape[2] == 1:
                inf_frame = cv2.cvtColor(inf_frame, cv2.COLOR_GRAY2BGR)
            elif inf_frame.shape[2] == 4:
                inf_frame = cv2.cvtColor(inf_frame, cv2.COLOR_BGRA2BGR)
            elif inf_frame.shape[2] != 3:
                raise InferenceError(f"Unsupported channel count: {inf_frame.shape[2]}")

        # Normalize float dtype to uint8 if needed
        if inf_frame.dtype != np.uint8:
            if np.issubdtype(inf_frame.dtype, np.floating) and float(np.nanmax(inf_frame)) <= 1.0:
                inf_frame = (np.clip(inf_frame, 0.0, 1.0) * 255.0).astype(np.uint8)
            else:
                inf_frame = np.clip(inf_frame, 0, 255).astype(np.uint8)

        if context is None:
            context = DetectionContext(
                frame_number=0,
                timestamp=time.time(),
                original_frame_shape=(h, w),
            )

        start_time = time.perf_counter()

        try:
            # Person-only class filter (classes=[0]) dramatically accelerates CPU NMS
            kwargs = {
                "conf": self.config.confidence_threshold,
                "iou": self.config.iou_threshold,
                "max_det": self.config.max_detections,
                "verbose": False,
                "device": self.config.device,
                "classes": [self.config.person_class_id],
            }
            if self.config.half_precision and self.config.device != "cpu":
                kwargs["half"] = True

            results = self._model(inf_frame, **kwargs)
            processing_time_ms = (time.perf_counter() - start_time) * 1000.0

            detections = self._parse_results(results[0], (h, w), context)
            raw_boxes_total = len(results[0].boxes) if results[0].boxes is not None else 0
            post_nms_total = len(detections)
            is_aerial = False

            # Adaptive aerial sliced inference fallback for high-altitude nadir drone views
            # Activates when standard full-frame YOLO returns 0 person detections on small crowd heads
            if len(detections) == 0 and getattr(self.config, "enable_aerial_slicing", True):
                f_num = context.frame_number if context else 0
                logger.info(
                    f"[DETECTION DIAGNOSTIC] Frame {f_num}: Standard YOLO returned 0 person detections "
                    f"(raw={raw_boxes_total}, conf_thresh={self.config.confidence_threshold:.2f}). "
                    f"Engaging adaptive aerial sliced inference for small crowd heads..."
                )
                aerial_t0 = time.perf_counter()
                aerial_dets, tiled_raw, tiled_post_nms = self._detect_aerial_tiled(inf_frame, context)
                if aerial_dets:
                    detections = aerial_dets
                    aerial_ms = (time.perf_counter() - aerial_t0) * 1000.0
                    processing_time_ms += aerial_ms
                    raw_boxes_total = tiled_raw
                    post_nms_total = tiled_post_nms
                    is_aerial = True
                    logger.info(
                        f"[DETECTION DIAGNOSTIC] Frame {f_num}: Adaptive aerial sliced inference recovered "
                        f"{len(detections)} person detections in {aerial_ms:.1f}ms! "
                        f"(Raw tiled candidate boxes: {tiled_raw}, Post-NMS boxes: {tiled_post_nms})"
                    )
                else:
                    logger.debug(f"[DETECTION DIAGNOSTIC] Frame {f_num}: Adaptive aerial sliced inference returned 0 detections.")

            orig_h, orig_w = context.original_frame_shape if (context.original_frame_shape and context.original_frame_shape != (0, 0)) else (h, w)

            return DetectionResult(
                detections=detections,
                frame_number=context.frame_number,
                timestamp=context.timestamp,
                processing_time_ms=processing_time_ms,
                model_name=self._model_info.name if self._model_info else "yolov8n",
                image_width=orig_w,
                image_height=orig_h,
                orig_width=orig_w,
                orig_height=orig_h,
                scale_x=context.scale_x,
                scale_y=context.scale_y,
                pad_left=context.pad_left,
                pad_top=context.pad_top,
                raw_box_count=raw_boxes_total,
                post_nms_count=post_nms_total,
                is_aerial_slicing=is_aerial,
            )

        except InferenceError:
            raise
        except Exception as e:
            logger.error(f"Inference error: {e}")
            raise InferenceError(f"Detection failed: {e}")

    def _detect_aerial_tiled(self, inf_frame: np.ndarray, context: Optional[DetectionContext] = None) -> Tuple[List[Detection], int, int]:
        """
        Executes lightweight, CPU-friendly sliced inference (SAHI-style) across aerial drone frames.
        Magnifies small top-down heads into YOLO's receptive field to overcome standard COCO scale limitations.
        Returns: (detections: List[Detection], raw_candidate_boxes: int, post_nms_boxes: int).
        """
        h, w = inf_frame.shape[:2]
        if h <= 0 or w <= 0:
            return [], 0, 0

        # Determine optimal grid size based on aspect ratio and resolution
        if w >= 1000:
            nrows, ncols = 4, 6
        else:
            nrows = max(2, getattr(self.config, "aerial_tile_rows", 4))
            ncols = max(2, getattr(self.config, "aerial_tile_cols", 6))

        tile_h = max(32, h // nrows)
        tile_w = max(32, w // ncols)
        overlap = float(getattr(self.config, "aerial_overlap", 0.20))
        overlap_y = max(4, int(tile_h * overlap))
        overlap_x = max(4, int(tile_w * overlap))

        tiles = []
        offsets = []
        for r in range(nrows):
            y1 = max(0, r * tile_h - (overlap_y if r > 0 else 0))
            y2 = min(h, (r + 1) * tile_h + (overlap_y if r < nrows - 1 else 0))
            for c in range(ncols):
                x1 = max(0, c * tile_w - (overlap_x if c > 0 else 0))
                x2 = min(w, (c + 1) * tile_w + (overlap_x if c < ncols - 1 else 0))
                tiles.append(inf_frame[y1:y2, x1:x2])
                offsets.append((x1, y1))

        if not tiles:
            return [], 0, 0

        aerial_conf = float(getattr(self.config, "aerial_confidence", 0.08))
        aerial_iou = float(getattr(self.config, "aerial_iou_threshold", 0.60))
        try:
            t_results = self._model(
                tiles,
                conf=aerial_conf,
                iou=aerial_iou,
                classes=[self.config.person_class_id],
                verbose=False,
                device=self.config.device,
            )
        except Exception as e:
            logger.warning(f"Aerial tiled inference error: {e}")
            return [], 0, 0

        all_boxes = []
        all_scores = []
        for (ox, oy), tr in zip(offsets, t_results):
            if tr.boxes is not None and len(tr.boxes) > 0:
                b = tr.boxes.xyxy.cpu().numpy()
                s = tr.boxes.conf.cpu().numpy()
                for box, score in zip(b, s):
                    bw = float(box[2] - box[0])
                    bh = float(box[3] - box[1])
                    if bw > 2.0 and bh > 2.0:
                        all_boxes.append([int(box[0] + ox), int(box[1] + oy), int(bw), int(bh)])
                        all_scores.append(float(score))

        raw_cnt = len(all_boxes)
        if not all_boxes:
            return [], 0, 0

        # Global NMS to deduplicate boxes across overlapping tile boundaries
        indices = cv2.dnn.NMSBoxes(all_boxes, all_scores, aerial_conf, aerial_iou)
        post_nms_cnt = len(indices) if len(indices) > 0 else 0
        if post_nms_cnt == 0:
            return [], raw_cnt, 0

        # Determine coordinate remapping if context has downscaling/padding
        need_remapping = False
        scale_x = 1.0
        scale_y = 1.0
        pad_left = 0
        pad_top = 0
        orig_w = w
        orig_h = h

        if context is not None:
            if context.scale_x != 1.0 or context.scale_y != 1.0 or context.pad_left != 0 or context.pad_top != 0:
                need_remapping = True
                scale_x = context.scale_x
                scale_y = context.scale_y
                pad_left = context.pad_left
                pad_top = context.pad_top
                if context.original_frame_shape and context.original_frame_shape != (0, 0):
                    orig_h, orig_w = context.original_frame_shape
            elif context.original_frame_shape and context.original_frame_shape != (0, 0) and context.original_frame_shape != (h, w):
                orig_h, orig_w = context.original_frame_shape
                if w > 0 and h > 0:
                    need_remapping = True
                    scale_x = w / float(orig_w)
                    scale_y = h / float(orig_h)

        detections = []
        for idx in indices.flatten():
            bx, by, bw, bh = all_boxes[idx]
            conf_val = float(all_scores[idx])
            x1_raw, y1_raw = float(bx), float(by)
            x2_raw, y2_raw = float(bx + bw), float(by + bh)

            if need_remapping:
                x1 = (x1_raw - pad_left) / max(scale_x, 1e-6)
                y1 = (y1_raw - pad_top) / max(scale_y, 1e-6)
                x2 = (x2_raw - pad_left) / max(scale_x, 1e-6)
                y2 = (y2_raw - pad_top) / max(scale_y, 1e-6)
            else:
                x1, y1, x2, y2 = x1_raw, y1_raw, x2_raw, y2_raw

            x1 = float(np.clip(x1, 0, orig_w))
            y1 = float(np.clip(y1, 0, orig_h))
            x2 = float(np.clip(x2, 0, orig_w))
            y2 = float(np.clip(y2, 0, orig_h))

            if x2 <= x1 or y2 <= y1:
                continue

            detections.append(
                Detection(
                    bbox=[x1, y1, x2, y2],
                    confidence=conf_val,
                    class_id=self.config.person_class_id,
                    class_name=self.config.person_class_name,
                    track_id=None,
                )
            )

        return detections, raw_cnt, post_nms_cnt

    def _parse_results(self, result, frame_shape: tuple, context: Optional[DetectionContext] = None) -> List[Detection]:
        """Parses raw YOLO detection boxes and maps coordinates back to original frame space."""
        detections = []

        if result.boxes is None:
            return detections

        try:
            num_boxes = len(result.boxes)
        except (TypeError, AttributeError):
            num_boxes = 0

        if num_boxes == 0:
            return detections

        boxes = result.boxes.xyxy.cpu().numpy()
        confidences = result.boxes.conf.cpu().numpy()
        class_ids = result.boxes.cls.cpu().numpy().astype(int)

        # Determine whether coordinate remapping back to unpadded / unscaled original frame is needed
        need_remapping = False
        scale_x = 1.0
        scale_y = 1.0
        pad_left = 0
        pad_top = 0
        orig_w = frame_shape[1]
        orig_h = frame_shape[0]

        if context is not None:
            if context.scale_x != 1.0 or context.scale_y != 1.0 or context.pad_left != 0 or context.pad_top != 0:
                need_remapping = True
                scale_x = context.scale_x
                scale_y = context.scale_y
                pad_left = context.pad_left
                pad_top = context.pad_top
                if context.original_frame_shape and context.original_frame_shape != (0, 0):
                    orig_h, orig_w = context.original_frame_shape
            elif context.original_frame_shape and context.original_frame_shape != (0, 0) and context.original_frame_shape != frame_shape[:2]:
                orig_h, orig_w = context.original_frame_shape
                cur_h, cur_w = frame_shape[:2]
                if cur_w > 0 and cur_h > 0:
                    need_remapping = True
                    scale_x = cur_w / float(orig_w)
                    scale_y = cur_h / float(orig_h)

        dropped_class = 0
        dropped_conf = 0
        dropped_degenerate = 0

        for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
            if cls_id != self.config.person_class_id:
                dropped_class += 1
                continue

            if conf < self.config.confidence_threshold:
                dropped_conf += 1
                continue

            b = box.tolist()
            if need_remapping:
                x1 = (b[0] - pad_left) / max(scale_x, 1e-6)
                y1 = (b[1] - pad_top) / max(scale_y, 1e-6)
                x2 = (b[2] - pad_left) / max(scale_x, 1e-6)
                y2 = (b[3] - pad_top) / max(scale_y, 1e-6)
            else:
                x1 = float(b[0])
                y1 = float(b[1])
                x2 = float(b[2])
                y2 = float(b[3])

            # Ensure coordinates are properly clamped within original frame dimensions
            x1 = float(np.clip(x1, 0, orig_w))
            y1 = float(np.clip(y1, 0, orig_h))
            x2 = float(np.clip(x2, 0, orig_w))
            y2 = float(np.clip(y2, 0, orig_h))

            # Skip degenerate boxes
            if x2 <= x1 or y2 <= y1:
                dropped_degenerate += 1
                continue

            mapped_box = [x1, y1, x2, y2]
            class_name = self._class_names.get(cls_id, self.config.person_class_name)

            detection = Detection(
                bbox=mapped_box,
                confidence=float(conf),
                class_id=int(cls_id),
                class_name=class_name,
                track_id=None,
            )
            detections.append(detection)

        if getattr(self.config, "diagnostic_logging", True):
            f_num = context.frame_number if context else 0
            logger.debug(
                f"[DETECTION DIAGNOSTIC] Frame {f_num}: Parse raw boxes={num_boxes}, "
                f"person_class_matches={num_boxes - dropped_class}, "
                f"dropped_conf={dropped_conf} (<{self.config.confidence_threshold:.2f}), "
                f"dropped_degenerate={dropped_degenerate}, output_detections={len(detections)}"
            )

        return detections

    def unload_model(self) -> None:
        """Releases YOLO weights and frees CPU memory."""
        if self._model is not None:
            del self._model
            self._model = None
            self._is_loaded = False
            self._model_info = None
            logger.info("YOLO model unloaded")

    def get_model_info(self) -> Optional[ModelInfo]:
        return self._model_info


# Class alias for SENTINEL pipeline naming clarity
YOLOPersonDetector = YOLODetector


def create_detector(config: Optional[DetectorConfig] = None) -> YOLODetector:
    """Factory creating a configured YOLODetector instance."""
    if config is None:
        config = DetectorConfig()
    return YOLODetector(config)
