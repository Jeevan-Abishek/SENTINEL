"""
Prepare VisDrone / DroneCrowd dataset annotations into YOLO format for SENTINEL fine-tuning.

Converts DroneCrowd `(x, y)` head-center point annotations into perspective- and density-scaled
YOLO bounding boxes (`class 0: person`), splits cleanly by sequence into train/val sets, writes
`dronecrowd_yolo.yaml`, and optionally packs sample sequences into `.mp4` clips for Live Monitoring.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path
from typing import Dict, List

_SCRIPT_DIR = Path(__file__).resolve().parent
_SENTINEL_ROOT = _SCRIPT_DIR.parent
_WS_ROOT = _SENTINEL_ROOT.parent
for _p in (str(_WS_ROOT), str(_SENTINEL_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.detection.dronecrowd_dataset import (
    DroneCrowdDataset,
    DroneCrowdFrameSample,
    sample_to_yolo_lines,
)


def prepare_dronecrowd_dataset(
    dataset_root: Path,
    output_dir: Path,
    val_ratio: float = 0.2,
    min_box_px: float = 12.0,
    max_box_px: float = 48.0,
    pack_sample_clips: bool = False,
    max_sample_clips: int = 3,
    max_samples: int | None = None,
) -> dict:
    """Convert DroneCrowd point annotations into YOLO format + optional MP4 sample clips."""
    dataset = DroneCrowdDataset(dataset_root)
    samples = dataset.discover(max_samples=max_samples)
    if not samples:
        print(
            f"[DroneCrowd] No sequences/images found under '{dataset_root}'.\n"
            f"Download ECCV2020/Full data from https://github.com/VisDrone/DroneCrowd and extract into:\n"
            f"  - {dataset_root / 'sequences'}\n"
            f"  - {dataset_root / 'annotations'}\n"
            f"Then re-run: python sentinel/scripts/prepare_dronecrowd.py --pack-sample-clips"
        )
        return {"total_frames": 0, "total_heads": 0, "train_frames": 0, "val_frames": 0, "clips_packed": 0}

    # Group by sequence_id so train & val never leak consecutive frames from the same video
    by_seq: Dict[str, List[DroneCrowdFrameSample]] = {}
    for s in samples:
        by_seq.setdefault(s.sequence_id, []).append(s)

    seq_ids = sorted(by_seq.keys())
    n_val_seqs = max(1, int(round(len(seq_ids) * val_ratio))) if len(seq_ids) > 1 else 0
    val_seq_set = set(seq_ids[-n_val_seqs:]) if n_val_seqs > 0 else set()

    for split in ("train", "val"):
        (output_dir / "images" / split).mkdir(parents=True, exist_ok=True)
        (output_dir / "labels" / split).mkdir(parents=True, exist_ok=True)

    stats = {
        "total_sequences": len(seq_ids),
        "total_frames": 0,
        "annotated_frames": 0,
        "total_heads": 0,
        "train_frames": 0,
        "val_frames": 0,
        "clips_packed": 0,
    }

    for seq_id in seq_ids:
        seq_samples = sorted(by_seq[seq_id], key=lambda x: (x.frame_id, x.image_path.name))
        split = "val" if seq_id in val_seq_set else "train"
        safe_seq = seq_id.replace("/", "_").replace("\\", "_")

        for sample in seq_samples:
            stats["total_frames"] += 1
            if split == "val":
                stats["val_frames"] += 1
            else:
                stats["train_frames"] += 1

            out_stem = f"{safe_seq}_{sample.image_path.stem}"
            dst_img = output_dir / "images" / split / f"{out_stem}{sample.image_path.suffix}"
            dst_lbl = output_dir / "labels" / split / f"{out_stem}.txt"

            shutil.copy2(sample.image_path, dst_img)
            yolo_lines = sample_to_yolo_lines(
                sample,
                class_id=0,
                min_box_px=min_box_px,
                max_box_px=max_box_px,
            )
            dst_lbl.write_text("\n".join(yolo_lines) + ("\n" if yolo_lines else ""), encoding="utf-8")

            if sample.points:
                stats["annotated_frames"] += 1
                stats["total_heads"] += len(yolo_lines)

    yaml_path = output_dir / "dronecrowd_yolo.yaml"
    yaml_content = (
        f"path: {output_dir.resolve().as_posix()}\n"
        f"train: images/train\n"
        f"val: images/val\n"
        f"nc: 1\n"
        f"names:\n"
        f"  0: person\n"
    )
    yaml_path.write_text(yaml_content, encoding="utf-8")

    if pack_sample_clips:
        clips_dir = dataset_root / "sample_clips"
        clips_dir.mkdir(parents=True, exist_ok=True)
        for seq_id in seq_ids[:max_sample_clips]:
            seq_imgs = [s.image_path for s in sorted(by_seq[seq_id], key=lambda x: (x.frame_id, x.image_path.name))]
            safe_seq = seq_id.replace("/", "_").replace("\\", "_")
            out_mp4 = clips_dir / f"dronecrowd_{safe_seq}.mp4"
            if DroneCrowdDataset.pack_sequence_to_mp4(seq_imgs, out_mp4, fps=25.0) is not None:
                stats["clips_packed"] += 1

    print(
        f"[DroneCrowd] Prepared YOLO dataset at {output_dir}\n"
        f"  Sequences     : {stats['total_sequences']}\n"
        f"  Total Frames  : {stats['total_frames']} (Train={stats['train_frames']}, Val={stats['val_frames']})\n"
        f"  Head Labels   : {stats['total_heads']} across {stats['annotated_frames']} annotated frames\n"
        f"  YAML Config   : {yaml_path}\n"
        f"  Sample Clips  : {stats['clips_packed']} MP4(s) exported to {dataset_root / 'sample_clips'}"
    )
    return stats


def main():
    parser = argparse.ArgumentParser(description="Convert VisDrone/DroneCrowd head points into YOLO training data.")
    parser.add_argument(
        "--dataset-root",
        type=Path,
        default=_SENTINEL_ROOT / "data" / "dronecrowd",
        help="Root DroneCrowd dataset folder containing sequences/ and annotations/",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=_SENTINEL_ROOT / "data" / "dronecrowd" / "yolo_formatted",
        help="Output YOLO dataset directory",
    )
    parser.add_argument("--val-ratio", type=float, default=0.2, help="Fraction of sequences reserved for validation")
    parser.add_argument("--min-box-px", type=float, default=12.0, help="Minimum converted head box width/height in pixels")
    parser.add_argument("--max-box-px", type=float, default=48.0, help="Maximum converted head box width/height in pixels")
    parser.add_argument("--pack-sample-clips", action="store_true", help="Export sample MP4 clips for Live Monitoring")
    parser.add_argument("--max-sample-clips", type=int, default=3, help="Max sequences to pack into MP4 clips")
    parser.add_argument("--max-samples", type=int, default=None, help="Optional cap on processed frames")
    args = parser.parse_args()

    prepare_dronecrowd_dataset(
        dataset_root=args.dataset_root,
        output_dir=args.output_dir,
        val_ratio=args.val_ratio,
        min_box_px=args.min_box_px,
        max_box_px=args.max_box_px,
        pack_sample_clips=args.pack_sample_clips,
        max_sample_clips=args.max_sample_clips,
        max_samples=args.max_samples,
    )


if __name__ == "__main__":
    main()
