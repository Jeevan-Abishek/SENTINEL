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
    """Ultralytics YOLO person detector optimized for real-time elevated surveillance camera feeds on CPU."""

    def __init__(self, config: Optional[DetectorConfig] = None):
        if config is None:
            config = DetectorConfig(
                model_path=str(settings.resolved_yolo_model_path),
                confidence_threshold=settings.default_confidence_threshold,
                iou_threshold=settings.default_iou_threshold,
                enable_dense_slicing=getattr(settings, "dense_crowd_slicing_enabled", True),
                enable_aerial_slicing=getattr(settings, "dense_crowd_slicing_enabled", True),
                aerial_confidence=getattr(settings, "dense_crowd_confidence_threshold", 0.10),
                aerial_iou_threshold=getattr(settings, "dense_crowd_iou_threshold", 0.65),
                slicing_trigger_max_detections=getattr(settings, "dense_crowd_slicing_trigger_max", 35),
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

            candidate_paths = []
            # Automatically prefer fine-tuned DroneCrowd aerial head weights when available
            if target_name in ("yolov8n.pt", "yolov8.pt", "yolo.pt", "yolov8n_dronecrowd.pt", "") or not target_name:
                candidate_paths.extend([
                    settings.models_dir / "yolov8n_dronecrowd.pt",
                    Path("sentinel/data/models/yolov8n_dronecrowd.pt"),
                    Path("data/models/yolov8n_dronecrowd.pt"),
                    settings.base_dir / "yolov8n_dronecrowd.pt",
                    Path("yolov8n_dronecrowd.pt"),
                ])

            candidate_paths.extend([
                model_path,
                settings.models_dir / target_name,
                settings.base_dir / target_name,
                settings.base_dir / "data" / "models" / target_name,
                Path("sentinel/data/models") / target_name,
                Path("sentinel") / target_name,
                Path("data/models") / target_name,
                Path(target_name),
            ])

            # Fallback to base YOLOv8n weights if DroneCrowd fine-tuned weights are not present
            if target_name in ("yolov8n.pt", "yolov8.pt", "yolo.pt", "yolov8n_dronecrowd.pt", "") or not target_name:
                candidate_paths.extend([
                    settings.resolved_yolo_model_path,
                    settings.models_dir / "yolov8n.pt",
                    settings.base_dir / "yolov8n.pt",
                    Path("sentinel/data/models/yolov8n.pt"),
                    Path("sentinel/yolov8n.pt"),
                    Path("data/models/yolov8n.pt"),
                    Path("yolov8n.pt"),
                ])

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
            inf_frame, was_low_light = self._enhance_low_light_if_needed(inf_frame)
            full_conf = min(float(self.config.confidence_threshold), 0.16 if was_low_light else 0.18)
            full_iou = float(self.config.iou_threshold)
            full_imgsz = int(getattr(self.config, "full_frame_imgsz", 1280)) if max(w, h) >= 800 else 640
            # Person-only class filter (classes=[0]) dramatically accelerates CPU NMS
            kwargs = {
                "conf": full_conf,
                "iou": full_iou,
                "max_det": int(getattr(self.config, "max_detections", 1000)),
                "verbose": False,
                "device": self.config.device,
                "classes": [self.config.person_class_id],
                "imgsz": full_imgsz,
            }
            if self.config.half_precision and self.config.device != "cpu":
                kwargs["half"] = True

            results = self._model(inf_frame, **kwargs)
            processing_time_ms = (time.perf_counter() - start_time) * 1000.0

            detections = self._parse_results(results[0], (h, w), context, conf_threshold=full_conf)
            raw_boxes_total = len(results[0].boxes) if results[0].boxes is not None else 0
            post_nms_total = len(detections)
            is_sliced = False

            # High-recall multi-scale SAHI-style overlapping grid inference for elevated/dense crowds.
            # Never stops early on moderately crowded scenes so inner crowd clusters and small heads are preserved.
            slicing_enabled = (
                self.config.enable_dense_slicing
                if getattr(self.config, "enable_dense_slicing", None) is not None
                else getattr(self.config, "enable_aerial_slicing", True)
            )
            trigger_max = int(getattr(self.config, "slicing_trigger_max_detections", 1000))
            if slicing_enabled and len(detections) <= trigger_max and float(np.std(inf_frame)) >= 1.0:
                f_num = context.frame_number if context else 0
                logger.info(
                    f"[DETECTION DIAGNOSTIC] Frame {f_num}: Full-frame YOLO (imgsz={full_imgsz}, conf={full_conf:.2f}, low_light={was_low_light}) "
                    f"returned {len(detections)} detections. Engaging high-recall multi-scale sliced inference..."
                )
                slice_t0 = time.perf_counter()
                tiled_dets, tiled_raw, _ = self._detect_aerial_tiled(
                    inf_frame, context, low_light_boost=was_low_light
                )
                if tiled_dets:
                    slice_ms = (time.perf_counter() - slice_t0) * 1000.0
                    processing_time_ms += slice_ms
                    merge_iou = float(getattr(self.config, "aerial_iou_threshold", 0.45))
                    eff_merge_score = min(float(getattr(self.config, "aerial_confidence", 0.07)), 0.06 if was_low_light else 0.07)
                    detections = self._merge_detections_nms(
                        detections + tiled_dets,
                        iou_threshold=merge_iou,
                        use_soft_nms=bool(getattr(self.config, "use_soft_nms", True)),
                        sigma=float(getattr(self.config, "soft_nms_sigma", 0.45)),
                        score_threshold=eff_merge_score,
                    )
                    raw_boxes_total += tiled_raw
                    post_nms_total = len(detections)
                    is_sliced = True
                    logger.info(
                        f"[DETECTION DIAGNOSTIC] Frame {f_num}: Multi-scale sliced inference merged "
                        f"{len(detections)} person detections in {slice_ms:.1f}ms "
                        f"(Raw candidate boxes: {raw_boxes_total}, Post-NMS boxes: {post_nms_total})"
                    )
                else:
                    logger.debug(f"[DETECTION DIAGNOSTIC] Frame {f_num}: Dense-crowd sliced inference added 0 detections.")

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
                is_aerial_slicing=is_sliced,
                is_dense_slicing=is_sliced,
            )

        except InferenceError:
            raise
        except Exception as e:
            logger.error(f"Inference error: {e}")
            raise InferenceError(f"Detection failed: {e}")

    @staticmethod
    def _soft_nms_indices(
        boxes_xywh: List[List[float]],
        scores: List[float],
        iou_threshold: float = 0.45,
        sigma: float = 0.50,
        score_threshold: float = 0.08,
    ) -> List[int]:
        """Gaussian Soft-NMS preserving adjacent crowd members while deduplicating overlapped tile boxes."""
        if not boxes_xywh:
            return []
        b = np.asarray(boxes_xywh, dtype=np.float32)
        x1 = b[:, 0]
        y1 = b[:, 1]
        x2 = b[:, 0] + b[:, 2]
        y2 = b[:, 1] + b[:, 3]
        areas = np.maximum(1.0, b[:, 2] * b[:, 3])
        s = np.asarray(scores, dtype=np.float32).copy()
        order = list(range(len(boxes_xywh)))
        keep: List[int] = []
        while order:
            best_pos = int(np.argmax(s[order]))
            i = order.pop(best_pos)
            if s[i] < score_threshold:
                continue
            keep.append(i)
            if not order:
                break
            rem = np.asarray(order, dtype=np.int32)
            xx1 = np.maximum(x1[i], x1[rem])
            yy1 = np.maximum(y1[i], y1[rem])
            xx2 = np.minimum(x2[i], x2[rem])
            yy2 = np.minimum(y2[i], y2[rem])
            inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
            iou = inter / np.maximum(1e-6, areas[i] + areas[rem] - inter)
            weight = np.where(iou > iou_threshold, np.exp(-(iou * iou) / max(sigma, 1e-3)), 1.0)
            s[rem] = s[rem] * weight
            order = [int(idx) for idx, sc in zip(rem, s[rem]) if sc >= score_threshold]
        return keep

    @classmethod
    def _merge_detections_nms(
        cls,
        detections: List[Detection],
        iou_threshold: float = 0.45,
        use_soft_nms: bool = True,
        sigma: float = 0.50,
        score_threshold: float = 0.08,
    ) -> List[Detection]:
        """Deduplicate merged multi-scale detections with Soft-NMS or hard NMS."""
        if len(detections) <= 1:
            return detections
        boxes_xywh = [
            [float(d.x1), float(d.y1), max(1.0, float(d.width)), max(1.0, float(d.height))]
            for d in detections
        ]
        scores = [float(d.confidence) for d in detections]
        if use_soft_nms:
            kept = cls._soft_nms_indices(
                boxes_xywh,
                scores,
                iou_threshold=float(iou_threshold),
                sigma=float(sigma),
                score_threshold=max(0.0, float(score_threshold)),
            )
            return [detections[i] for i in kept]
        indices = cv2.dnn.NMSBoxes(boxes_xywh, scores, score_threshold=0.0, nms_threshold=float(iou_threshold))
        if len(indices) == 0:
            return []
        return [detections[int(i)] for i in np.asarray(indices).flatten()]

    def _run_grid_scale(
        self,
        src_img: np.ndarray,
        nrows: int,
        ncols: int,
        overlap: float,
        conf: float,
        iou: float,
        min_px: float,
        scale_back_x: float = 1.0,
        scale_back_y: float = 1.0,
        imgsz: int = 640,
    ) -> Tuple[List[List[float]], List[float]]:
        """Execute batched overlapping grid YOLO inference and map boxes cleanly to target frame space."""
        sh, sw = src_img.shape[:2]
        if sh <= 0 or sw <= 0:
            return [], []

        tile_h = max(32, sh // nrows)
        tile_w = max(32, sw // ncols)
        overlap_y = max(4, int(tile_h * overlap))
        overlap_x = max(4, int(tile_w * overlap))

        tiles = []
        meta = []
        for r in range(nrows):
            y1 = max(0, r * tile_h - (overlap_y if r > 0 else 0))
            y2 = min(sh, (r + 1) * tile_h + (overlap_y if r < nrows - 1 else 0))
            for c in range(ncols):
                x1 = max(0, c * tile_w - (overlap_x if c > 0 else 0))
                x2 = min(sw, (c + 1) * tile_w + (overlap_x if c < ncols - 1 else 0))
                tiles.append(src_img[y1:y2, x1:x2])
                meta.append((x1, y1, max(1, x2 - x1), max(1, y2 - y1)))

        if not tiles:
            return [], []

        try:
            t_results = []
            max_det_val = int(getattr(self.config, "max_detections", 1000))
            batch_size = 12
            for start_idx in range(0, len(tiles), batch_size):
                batch_tiles = tiles[start_idx:start_idx + batch_size]
                batch_res = self._model(
                    batch_tiles,
                    conf=conf,
                    iou=iou,
                    max_det=max_det_val,
                    classes=[self.config.person_class_id],
                    imgsz=imgsz,
                    verbose=False,
                    device=self.config.device,
                )
                if isinstance(batch_res, (list, tuple)):
                    t_results.extend(batch_res)
                else:
                    t_results.append(batch_res)
        except Exception as e:
            logger.warning(f"Dense-crowd tiled inference error ({nrows}x{ncols}): {e}")
            return [], []

        if not isinstance(t_results, (list, tuple)) or len(t_results) != len(tiles):
            return [], []

        min_ar = float(getattr(self.config, "min_aspect_ratio", 0.12))
        max_ar = float(getattr(self.config, "max_aspect_ratio", 2.80))
        max_tile_ratio = float(getattr(self.config, "max_tile_box_ratio", 0.55))
        max_area_ratio = float(getattr(self.config, "max_frame_area_ratio", 0.025))
        src_area = float(sh * sw)

        out_boxes: List[List[float]] = []
        out_scores: List[float] = []
        for (ox, oy, tw_actual, th_actual), tr in zip(meta, t_results):
            if getattr(tr, "boxes", None) is None or len(tr.boxes) == 0:
                continue
            b_arr = tr.boxes.xyxy.cpu().numpy()
            s_arr = tr.boxes.conf.cpu().numpy()
            for box, score in zip(b_arr, s_arr):
                bw = float(box[2] - box[0])
                bh = float(box[3] - box[1])
                if bw < min_px or bh < min_px:
                    continue
                ar = bw / bh
                if not (min_ar <= ar <= max_ar):
                    continue
                # Filter out tile-spanning background blobs (boats/roofs/multi-crowd patches)
                if bw > max_tile_ratio * tw_actual and bh > max_tile_ratio * th_actual:
                    continue
                if (bw * bh) > max_area_ratio * src_area:
                    continue
                out_boxes.append([
                    float(box[0] + ox) * scale_back_x,
                    float(box[1] + oy) * scale_back_y,
                    bw * scale_back_x,
                    bh * scale_back_y,
                ])
                out_scores.append(float(score))

        return out_boxes, out_scores

    def _enhance_low_light_if_needed(self, frame_bgr: np.ndarray) -> Tuple[np.ndarray, bool]:
        """Apply fast adaptive gamma + LAB CLAHE contrast lift only on dim/night rally frames."""
        if not bool(getattr(self.config, "auto_low_light_enhance", True)):
            return frame_bgr, False
        try:
            probe = cv2.resize(frame_bgr, (160, 90), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(probe, cv2.COLOR_BGR2GRAY)
            mean_luma = float(np.mean(gray))
            p25_luma = float(np.percentile(gray, 25))
            luma_thresh = float(getattr(self.config, "low_light_luma_threshold", 95.0))
            if mean_luma >= luma_thresh and p25_luma >= 52.0:
                return frame_bgr, False

            gamma = 1.45 if (mean_luma < 75.0 or p25_luma < 35.0) else 1.22
            inv_gamma = 1.0 / gamma
            lut = np.array([((i / 255.0) ** inv_gamma) * 255.0 for i in range(256)], dtype=np.uint8)
            lifted = cv2.LUT(frame_bgr, lut)
            lab = cv2.cvtColor(lifted, cv2.COLOR_BGR2LAB)
            l_ch, a_ch, b_ch = cv2.split(lab)
            l_ch = cv2.createCLAHE(clipLimit=2.6, tileGridSize=(8, 8)).apply(l_ch)
            enhanced = cv2.cvtColor(cv2.merge((l_ch, a_ch, b_ch)), cv2.COLOR_LAB2BGR)
            return enhanced, True
        except Exception:
            return frame_bgr, False

    def _detect_aerial_tiled(
        self,
        inf_frame: np.ndarray,
        context: Optional[DetectionContext] = None,
        low_light_boost: bool = False,
    ) -> Tuple[List[Detection], int, int]:
        """
        Executes high-recall multi-scale SAHI-style overlapping grid inference for elevated surveillance camera frames.
        Combines coarse overlapping grids, fine high-density crowd patches, and scaled-pyramid grids so small
        top-down heads and densely packed crowd clusters are captured cleanly.
        Returns: (detections: List[Detection], raw_candidate_boxes: int, post_nms_boxes: int).
        """
        h, w = inf_frame.shape[:2]
        if h <= 0 or w <= 0:
            return [], 0, 0

        overlap = max(0.25, float(getattr(self.config, "aerial_overlap", 0.28)))
        base_slice_conf = float(getattr(self.config, "aerial_confidence", 0.07))
        slice_conf = min(base_slice_conf, 0.06) if low_light_boost else base_slice_conf
        slice_iou = float(getattr(self.config, "aerial_iou_threshold", 0.45))
        coarse_conf = min(float(self.config.confidence_threshold), 0.14 if low_light_boost else 0.16)

        all_boxes: List[List[float]] = []
        all_scores: List[float] = []

        # 1. Coarse overlapping 3x3 grid for mid-range & cross-boundary subjects
        b_coarse, s_coarse = self._run_grid_scale(
            inf_frame, nrows=3, ncols=3, overlap=overlap, conf=coarse_conf, iou=slice_iou, min_px=4.0, imgsz=640
        )
        all_boxes.extend(b_coarse)
        all_scores.extend(s_coarse)

        # 2. High-resolution fine overlapping grid (6x9 on HD/FHD, or configured 4x6 on smaller frames)
        if w >= 1000:
            fine_rows, fine_cols, fine_min_px = 6, 9, 3.0
        else:
            fine_rows = max(2, getattr(self.config, "aerial_tile_rows", 4))
            fine_cols = max(2, getattr(self.config, "aerial_tile_cols", 6))
            fine_min_px = 2.0

        b_fine, s_fine = self._run_grid_scale(
            inf_frame, nrows=fine_rows, ncols=fine_cols, overlap=overlap, conf=slice_conf, iou=slice_iou, min_px=fine_min_px, imgsz=640
        )
        all_boxes.extend(b_fine)
        all_scores.extend(s_fine)

        # 3. Scaled-pyramid 4x6 grid at 640px effective width to catch densely clustered top-down heads
        if w >= 800:
            pyr_w = 640
            pyr_h = max(32, int(round(h * (pyr_w / float(w)))))
            pyr_img = cv2.resize(inf_frame, (pyr_w, pyr_h), interpolation=cv2.INTER_AREA)
            b_pyr, s_pyr = self._run_grid_scale(
                pyr_img,
                nrows=max(2, getattr(self.config, "aerial_tile_rows", 4)),
                ncols=max(2, getattr(self.config, "aerial_tile_cols", 6)),
                overlap=overlap,
                conf=slice_conf,
                iou=slice_iou,
                min_px=2.0,
                scale_back_x=float(w) / float(pyr_w),
                scale_back_y=float(h) / float(pyr_h),
                imgsz=640,
            )
            all_boxes.extend(b_pyr)
            all_scores.extend(s_pyr)

        raw_cnt = len(all_boxes)
        if not all_boxes:
            return [], 0, 0

        # Global Soft-NMS / NMS across multi-scale overlapping tile boundaries
        if bool(getattr(self.config, "use_soft_nms", True)):
            kept_indices = self._soft_nms_indices(
                all_boxes,
                all_scores,
                iou_threshold=slice_iou,
                sigma=float(getattr(self.config, "soft_nms_sigma", 0.45)),
                score_threshold=slice_conf,
            )
        else:
            indices = cv2.dnn.NMSBoxes(all_boxes, all_scores, slice_conf, slice_iou)
            kept_indices = [int(i) for i in np.asarray(indices).flatten()] if len(indices) > 0 else []

        post_nms_cnt = len(kept_indices)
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
        for idx in kept_indices:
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

    def _parse_results(
        self,
        result,
        frame_shape: tuple,
        context: Optional[DetectionContext] = None,
        conf_threshold: Optional[float] = None,
    ) -> List[Detection]:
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

        eff_conf = float(conf_threshold) if conf_threshold is not None else float(self.config.confidence_threshold)

        for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
            if cls_id != self.config.person_class_id:
                dropped_class += 1
                continue

            if conf < eff_conf:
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
                f"dropped_conf={dropped_conf} (<{eff_conf:.2f}), "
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
