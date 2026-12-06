"""
Evaluate SENTINEL YOLODetector crowd counting & head localization against DroneCrowd ground truth.

Computes MAE (Mean Absolute Error), RMSE, Total Count Recall, Point-in-Box Localization Recall,
and per-frame inference latency across annotated DroneCrowd sequences or sample video frames.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np

_SCRIPT_DIR = Path(__file__).resolve().parent
_SENTINEL_ROOT = _SCRIPT_DIR.parent
_WS_ROOT = _SENTINEL_ROOT.parent
for _p in (str(_WS_ROOT), str(_SENTINEL_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.config import settings
from app.detection.detector import DetectionContext
from app.detection.dronecrowd_dataset import DroneCrowdDataset, DroneCrowdPointAnnotation
from app.detection.models import DetectorConfig
from app.detection.yolo_detector import YOLODetector


def compute_spatial_head_recall(
    gt_points: List[DroneCrowdPointAnnotation],
    pred_boxes: List[List[float]],
    tolerance_px: float = 12.0,
) -> Tuple[int, float]:
    """
    Match each predicted bounding box to at most one ground-truth `(x, y)` head point within
    expanded box bounds (`tolerance_px` margin) and return `(matched_count, recall_fraction)`.
    """
    if not gt_points:
        return 0, 1.0 if not pred_boxes else 0.0
    if not pred_boxes:
        return 0, 0.0

    matched_gt = set()
    for bx1, by1, bx2, by2 in pred_boxes:
        cx_box = (bx1 + bx2) / 2.0
        cy_box = (by1 + by2) / 2.0
        best_idx = None
        best_dist = float("inf")
        for idx, pt in enumerate(gt_points):
            if idx in matched_gt:
                continue
            if (bx1 - tolerance_px) <= pt.x <= (bx2 + tolerance_px) and (by1 - tolerance_px) <= pt.y <= (by2 + tolerance_px):
                dist = math.hypot(pt.x - cx_box, pt.y - cy_box)
                if dist < best_dist:
                    best_dist = dist
                    best_idx = idx
        if best_idx is not None:
            matched_gt.add(best_idx)

    return len(matched_gt), float(len(matched_gt)) / float(len(gt_points))


def evaluate_dronecrowd(
    dataset_root: Path,
    model_path: Path,
    conf: float = 0.15,
    iou: float = 0.45,
    limit: int = 20,
) -> dict:
    """Run MAE / RMSE / Recall evaluation across annotated DroneCrowd frames."""
    dataset = DroneCrowdDataset(dataset_root)
    samples = [s for s in dataset.discover(max_samples=limit * 3) if s.head_count > 0][:limit]

    detector = YOLODetector(
        DetectorConfig(
            model_path=str(model_path),
            confidence_threshold=conf,
            iou_threshold=iou,
            device="cpu",
            enable_dense_slicing=True,
            enable_aerial_slicing=True,
            aerial_confidence=min(conf, 0.07),
            aerial_iou_threshold=iou,
            slicing_trigger_max_detections=1000,
        )
    )
    if not detector.load_model():
        raise RuntimeError(f"Failed to load YOLO weights from '{model_path}'")

    active_weights = detector.model_info.path if detector.model_info else str(model_path)
    print(f"[DroneCrowd Eval] Loaded model: {active_weights}")

    if not samples:
        print(
            f"[DroneCrowd Eval] No annotated DroneCrowd frames found in '{dataset_root}'.\n"
            f"Place DroneCrowd sequences + annotations inside '{dataset_root}', or run `--video <clip.mp4>` diagnostic."
        )
        return {"frames": 0, "mae": 0.0, "rmse": 0.0, "count_recall": 0.0, "spatial_recall": 0.0}

    abs_errors: List[float] = []
    sq_errors: List[float] = []
    total_gt = 0
    total_pred = 0
    total_matched = 0
    latencies_ms: List[float] = []

    for idx, sample in enumerate(samples):
        img = cv2.imread(str(sample.image_path))
        if img is None:
            continue
        ctx = DetectionContext(
            frame_number=sample.frame_id,
            timestamp=float(idx) / 25.0,
            original_frame_shape=(sample.height, sample.width),
        )
        res = detector.detect(img, ctx)
        pred_boxes = [d.bbox for d in res.detections]
        gt_cnt = sample.head_count
        pred_cnt = res.person_count
        matched_cnt, sp_rec = compute_spatial_head_recall(sample.points, pred_boxes)

        abs_err = abs(pred_cnt - gt_cnt)
        abs_errors.append(float(abs_err))
        sq_errors.append(float(abs_err * abs_err))
        total_gt += gt_cnt
        total_pred += pred_cnt
        total_matched += matched_cnt
        latencies_ms.append(res.processing_time_ms)

        print(
            f"  [{idx + 1}/{len(samples)}] {sample.sequence_id}/{sample.image_path.name}: "
            f"GT={gt_cnt}, Pred={pred_cnt}, Matched={matched_cnt} ({sp_rec * 100:.1f}%), {res.processing_time_ms:.0f}ms"
        )

    n_eval = max(1, len(abs_errors))
    mae = float(np.mean(abs_errors)) if abs_errors else 0.0
    rmse = float(math.sqrt(np.mean(sq_errors))) if sq_errors else 0.0
    count_recall = float(total_pred) / float(max(total_gt, 1))
    spatial_recall = float(total_matched) / float(max(total_gt, 1))
    avg_ms = float(np.mean(latencies_ms)) if latencies_ms else 0.0

    print(
        "\n========================================\n"
        "DRONECROWD BENCHMARK SUMMARY\n"
        f"  Frames Evaluated   : {len(abs_errors)} / {n_eval}\n"
        f"  Total GT Heads     : {total_gt}\n"
        f"  Total Predicted    : {total_pred}\n"
        f"  MAE                : {mae:.2f}\n"
        f"  RMSE               : {rmse:.2f}\n"
        f"  Count Recall Ratio : {count_recall * 100:.1f}%\n"
        f"  Spatial Recall     : {spatial_recall * 100:.1f}%\n"
        f"  Avg Latency        : {avg_ms:.1f} ms/frame\n"
        "========================================"
    )
    return {
        "frames": len(abs_errors),
        "mae": mae,
        "rmse": rmse,
        "count_recall": count_recall,
        "spatial_recall": spatial_recall,
        "avg_ms": avg_ms,
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate SENTINEL detector on VisDrone/DroneCrowd frames.")
    parser.add_argument(
        "--dataset-root",
        type=Path,
        default=_SENTINEL_ROOT / "data" / "dronecrowd",
        help="Root DroneCrowd dataset folder",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=settings.resolved_yolo_model_path,
        help="Path to YOLO weights (.pt)",
    )
    parser.add_argument("--conf", type=float, default=0.15, help="Detection confidence threshold")
    parser.add_argument("--iou", type=float, default=0.45, help="Soft-NMS / NMS IoU threshold")
    parser.add_argument("--limit", type=int, default=20, help="Maximum annotated frames to evaluate")
    args = parser.parse_args()

    evaluate_dronecrowd(
        dataset_root=args.dataset_root,
        model_path=args.model,
        conf=args.conf,
        iou=args.iou,
        limit=args.limit,
    )


if __name__ == "__main__":
    main()
