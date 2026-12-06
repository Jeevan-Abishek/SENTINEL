"""
VisDrone / DroneCrowd Dataset Loader & Head-Point Annotation Converter for SENTINEL.

Supports parsing official DroneCrowd `.mat` and `.txt` head-point annotations across both
`sequences/` + `annotations/` and `train_data/` / `test_data/` layouts, estimating
perspective- and density-adaptive head bounding boxes, exporting YOLO labels, and packing
image sequences into `.mp4` clips for Live Monitoring.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
import re

import cv2
import numpy as np
from loguru import logger

try:
    from scipy.io import loadmat
except ImportError:  # pragma: no cover
    loadmat = None

try:
    from scipy.spatial import cKDTree
except ImportError:  # pragma: no cover
    cKDTree = None


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


@dataclass
class DroneCrowdPointAnnotation:
    """Single annotated person/head point in a DroneCrowd frame."""

    x: float
    y: float
    track_id: Optional[int] = None
    frame_id: Optional[int] = None


@dataclass
class DroneCrowdFrameSample:
    """Annotated frame sample pairing image dimensions with ground-truth head points."""

    image_path: Path
    sequence_id: str
    frame_id: int
    width: int
    height: int
    points: List[DroneCrowdPointAnnotation] = field(default_factory=list)

    @property
    def head_count(self) -> int:
        return len(self.points)


def _extract_points_from_mat(mat_path: Path) -> Dict[Optional[int], List[DroneCrowdPointAnnotation]]:
    """Parse DroneCrowd / ShanghaiTech-style `.mat` ground-truth structures."""
    if loadmat is None or not mat_path.exists():
        return {}
    try:
        mat = loadmat(str(mat_path))
    except Exception as exc:
        logger.warning(f"Unable to load .mat file {mat_path}: {exc}")
        return {}

    coords: Optional[np.ndarray] = None
    for key in ("locations", "annPoints", "points", "gt_points", "point"):
        if key in mat:
            arr = np.asarray(mat[key])
            if arr.ndim == 2 and arr.shape[1] >= 2:
                coords = arr
                break

    if coords is None and "image_info" in mat:
        try:
            info = mat["image_info"]
            # Handle nested MATLAB cell arrays: image_info[0,0][0,0][0] -> (N, 2)
            node = info[0, 0]
            while isinstance(node, np.ndarray) and node.dtype == object and node.size > 0:
                node = node.flat[0]
            if hasattr(node, "dtype") and node.dtype.names:
                for field_name in ("location", "locations", "points"):
                    if field_name in node.dtype.names:
                        coords = np.asarray(node[field_name])
                        break
            elif isinstance(node, np.ndarray) and node.ndim == 2 and node.shape[1] >= 2:
                coords = node
        except Exception:
            coords = None

    # Fallback: scan numeric 2D arrays with >= 2 columns if non-standard variable name used
    if coords is None:
        for k, v in mat.items():
            if k.startswith("__"):
                continue
            arr = np.asarray(v)
            if np.issubdtype(arr.dtype, np.number) and arr.ndim == 2 and arr.shape[1] in (2, 3, 4):
                coords = arr
                break

    if coords is None or coords.size == 0:
        return {}

    grouped: Dict[Optional[int], List[DroneCrowdPointAnnotation]] = {}
    for row in coords:
        if len(row) >= 4:
            # Possible [frame_id, track_id, x, y] or [x, y, frame_id, track_id] heuristic
            fid = int(row[0]) if row[0] >= 0 else None
            tid = int(row[1]) if row[1] >= 0 else None
            px, py = float(row[2]), float(row[3])
            grouped.setdefault(fid, []).append(DroneCrowdPointAnnotation(x=px, y=py, track_id=tid, frame_id=fid))
        elif len(row) == 3:
            px, py, third = float(row[0]), float(row[1]), int(row[2])
            grouped.setdefault(None, []).append(DroneCrowdPointAnnotation(x=px, y=py, track_id=third))
        else:
            px, py = float(row[0]), float(row[1])
            grouped.setdefault(None, []).append(DroneCrowdPointAnnotation(x=px, y=py))
    return grouped


def _extract_points_from_txt(txt_path: Path) -> Dict[Optional[int], List[DroneCrowdPointAnnotation]]:
    """
    Parse `.txt` head-point or trajectory files supporting common VisDrone/DroneCrowd formats:
      - `x y` or `x,y` (per-frame file -> frame key `None`)
      - `frame_id,x,y`
      - `frame_id,track_id,x,y` or `frame_id,track_id,left,top,w,h,...` (converted to center)
    """
    if not txt_path.exists():
        return {}

    grouped: Dict[Optional[int], List[DroneCrowdPointAnnotation]] = {}
    try:
        text = txt_path.read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:
        logger.warning(f"Unable to read annotation txt {txt_path}: {exc}")
        return {}

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p for p in re.split(r"[\s,;]+", line) if p != ""]
        try:
            vals = [float(p) for p in parts]
        except ValueError:
            continue

        if len(vals) == 2:
            grouped.setdefault(None, []).append(DroneCrowdPointAnnotation(x=vals[0], y=vals[1]))
        elif len(vals) == 3:
            fid = int(vals[0])
            grouped.setdefault(fid, []).append(DroneCrowdPointAnnotation(x=vals[1], y=vals[2], frame_id=fid))
        elif len(vals) == 4:
            fid, tid = int(vals[0]), int(vals[1])
            grouped.setdefault(fid, []).append(DroneCrowdPointAnnotation(x=vals[2], y=vals[3], track_id=tid, frame_id=fid))
        elif len(vals) >= 6:
            fid, tid = int(vals[0]), int(vals[1])
            left, top, bw, bh = vals[2], vals[3], vals[4], vals[5]
            cx = left + bw / 2.0
            cy = top + bh / 2.0
            grouped.setdefault(fid, []).append(DroneCrowdPointAnnotation(x=cx, y=cy, track_id=tid, frame_id=fid))
    return grouped


def estimate_adaptive_head_boxes(
    points: Sequence[DroneCrowdPointAnnotation],
    img_width: int,
    img_height: int,
    base_scale_ratio: float = 0.020,
    min_box_px: float = 12.0,
    max_box_px: float = 48.0,
) -> List[Tuple[float, float, float, float]]:
    """
    Convert DroneCrowd `(x, y)` head centers into perspective- & density-scaled `[x1, y1, x2, y2]` boxes.

    Combines vertical perspective scaling (`y / img_height` since distant top-edge heads appear smaller
    than foreground bottom-edge heads) with k-nearest-neighbor crowd spacing so densely packed heads
    receive tight, non-overlapping bounding boxes.
    """
    if not points or img_width <= 0 or img_height <= 0:
        return []

    coords = np.array([[float(pt.x), float(pt.y)] for pt in points], dtype=np.float32)
    n_pts = len(coords)
    base_px = max(min_box_px, min(max_box_px, float(max(img_width, img_height)) * float(base_scale_ratio)))

    nn_dists = np.full(n_pts, base_px * 1.4, dtype=np.float32)
    if n_pts >= 2:
        k_val = min(4, n_pts)
        if cKDTree is not None:
            tree = cKDTree(coords)
            dists, _ = tree.query(coords, k=k_val)
            # Column 0 is self-distance (0.0); average non-zero nearest neighbors
            nn_dists = np.mean(dists[:, 1:k_val], axis=1)
        elif n_pts <= 1500:
            diff = coords[:, None, :] - coords[None, :, :]
            dmat = np.hypot(diff[:, :, 0], diff[:, :, 1])
            np.fill_diagonal(dmat, np.inf)
            part = np.partition(dmat, k_val - 2, axis=1)[:, : k_val - 1]
            nn_dists = np.mean(part, axis=1)

    boxes: List[Tuple[float, float, float, float]] = []
    for idx, (cx, cy) in enumerate(coords):
        # Perspective factor: 0.72 near top horizon -> 1.18 near bottom foreground
        rel_y = float(np.clip(cy / max(float(img_height), 1.0), 0.0, 1.0))
        persp_scale = 0.72 + 0.46 * rel_y
        persp_px = base_px * persp_scale

        # Density spacing cap (avoid spanning two neighboring heads)
        local_spacing = float(nn_dists[idx]) * 0.85
        box_w = float(np.clip(0.55 * persp_px + 0.45 * local_spacing, min_box_px, max_box_px))
        # Upper-body/head aerial silhouette slightly taller than wide in angled views
        box_h = float(np.clip(box_w * (1.08 + 0.14 * rel_y), min_box_px, max_box_px * 1.2))

        x1 = float(np.clip(cx - box_w / 2.0, 0.0, float(img_width - 1)))
        y1 = float(np.clip(cy - box_h * 0.42, 0.0, float(img_height - 1)))
        x2 = float(np.clip(cx + box_w / 2.0, x1 + 2.0, float(img_width)))
        y2 = float(np.clip(cy + box_h * 0.58, y1 + 2.0, float(img_height)))
        boxes.append((x1, y1, x2, y2))
    return boxes


def sample_to_yolo_lines(
    sample: DroneCrowdFrameSample,
    class_id: int = 0,
    min_box_px: float = 12.0,
    max_box_px: float = 48.0,
) -> List[str]:
    """Convert a `DroneCrowdFrameSample` into YOLO normalized `class cx cy w h` label lines."""
    boxes = estimate_adaptive_head_boxes(
        sample.points,
        img_width=sample.width,
        img_height=sample.height,
        min_box_px=min_box_px,
        max_box_px=max_box_px,
    )
    lines: List[str] = []
    w_inv = 1.0 / max(float(sample.width), 1.0)
    h_inv = 1.0 / max(float(sample.height), 1.0)
    for x1, y1, x2, y2 in boxes:
        cx = ((x1 + x2) / 2.0) * w_inv
        cy = ((y1 + y2) / 2.0) * h_inv
        bw = (x2 - x1) * w_inv
        bh = (y2 - y1) * h_inv
        if bw > 0.0 and bh > 0.0:
            lines.append(
                f"{class_id} {np.clip(cx, 0.0, 1.0):.6f} {np.clip(cy, 0.0, 1.0):.6f} "
                f"{np.clip(bw, 0.0, 1.0):.6f} {np.clip(bh, 0.0, 1.0):.6f}"
            )
    return lines


class DroneCrowdDataset:
    """
    Unified loader & converter for VisDrone/DroneCrowd image sequences and point annotations.

    Automatically handles:
      - `sentinel/data/dronecrowd/sequences/<seq>/<frame>.jpg` + `annotations/<seq>.txt|.mat`
      - `train_data/images/...` & `train_data/ground_truth/GT_img*.mat|.txt`
      - Flat `images/` + `annotations/` layouts
    """

    def __init__(self, root_dir: Path | str):
        self.root_dir = Path(root_dir)
        self._samples: List[DroneCrowdFrameSample] = []

    @staticmethod
    def _parse_frame_num(path: Path) -> int:
        nums = re.findall(r"\d+", path.stem)
        return int(nums[-1]) if nums else 0

    def _index_annotation_files(self) -> Dict[str, Path]:
        ann_map: Dict[str, Path] = {}
        for sub in ("annotations", "ground_truth", "train_data/ground_truth", "test_data/ground_truth", "val_data/ground_truth"):
            ann_dir = self.root_dir / sub
            if not ann_dir.exists():
                continue
            for p in ann_dir.rglob("*"):
                if p.is_file() and p.suffix.lower() in (".mat", ".txt", ".csv"):
                    ann_map[p.stem.lower()] = p
                    ann_map[str(p.relative_to(ann_dir).with_suffix("")).replace("\\", "/").lower()] = p
        return ann_map

    def _find_matching_annotation(
        self, img_path: Path, seq_id: str, ann_index: Dict[str, Path]
    ) -> Optional[Path]:
        stem = img_path.stem.lower()
        candidates = [
            f"{seq_id.lower()}/{stem}",
            f"gt_{stem}",
            f"gt_img{stem}",
            stem,
            seq_id.lower(),
            f"gt_{seq_id.lower()}",
        ]
        for cand in candidates:
            if cand in ann_index:
                return ann_index[cand]
        return None

    def discover(self, max_samples: Optional[int] = None) -> List[DroneCrowdFrameSample]:
        """Scan DroneCrowd sequences and load matching ground-truth head points."""
        self._samples = []
        ann_index = self._index_annotation_files()
        parsed_cache: Dict[Path, Dict[Optional[int], List[DroneCrowdPointAnnotation]]] = {}

        img_roots = [
            self.root_dir / sub
            for sub in ("sequences", "images", "train_data/images", "test_data/images", "val_data/images")
            if (self.root_dir / sub).exists()
        ]
        seen_paths: set[Path] = set()

        for img_root in img_roots:
            for img_path in sorted(img_root.rglob("*")):
                if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                resolved = img_path.resolve()
                if resolved in seen_paths:
                    continue
                seen_paths.add(resolved)

                rel = img_path.relative_to(img_root)
                seq_id = rel.parent.as_posix() if rel.parent != Path(".") else "default_seq"
                frame_num = self._parse_frame_num(img_path)

                ann_path = self._find_matching_annotation(img_path, seq_id, ann_index)
                points: List[DroneCrowdPointAnnotation] = []
                if ann_path is not None:
                    if ann_path not in parsed_cache:
                        if ann_path.suffix.lower() == ".mat":
                            parsed_cache[ann_path] = _extract_points_from_mat(ann_path)
                        else:
                            parsed_cache[ann_path] = _extract_points_from_txt(ann_path)
                    grouped = parsed_cache[ann_path]
                    if frame_num in grouped:
                        points = grouped[frame_num]
                    elif None in grouped:
                        points = grouped[None]

                img_mat = cv2.imread(str(img_path))
                if img_mat is None:
                    continue
                ih, iw = img_mat.shape[:2]
                self._samples.append(
                    DroneCrowdFrameSample(
                        image_path=img_path,
                        sequence_id=seq_id,
                        frame_id=frame_num,
                        width=iw,
                        height=ih,
                        points=points,
                    )
                )
                if max_samples is not None and len(self._samples) >= max_samples:
                    return self._samples
        return self._samples

    @staticmethod
    def pack_sequence_to_mp4(
        image_paths: Sequence[Path],
        out_mp4: Path,
        fps: float = 25.0,
    ) -> Optional[Path]:
        """Encode a sorted image sequence into an H.264/mp4v clip for Live Monitoring playback."""
        if not image_paths:
            return None
        first = cv2.imread(str(image_paths[0]))
        if first is None:
            return None
        h, w = first.shape[:2]
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        writer = cv2.VideoWriter(str(out_mp4), cv2.VideoWriter_fourcc(*"mp4v"), float(fps), (w, h))
        if not writer.isOpened():
            writer.release()
            return None
        try:
            for p in image_paths:
                frame = cv2.imread(str(p))
                if frame is None:
                    continue
                if frame.shape[:2] != (h, w):
                    frame = cv2.resize(frame, (w, h))
                writer.write(frame)
        finally:
            writer.release()
        return out_mp4
