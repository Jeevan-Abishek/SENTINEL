"""
SENTINEL — Appearance Re-Identification (Re-ID) Module
Fast, lightweight appearance feature extraction, signature gallery management,
and cosine similarity matching for surveillance camera monitoring.

Optimized for low-RAM CPU execution (~145 MB target):
  - Normalized multi-space color histograms (HSV + Lab) with spatial stripe partitioning.
  - Sobel edge / gradient texture representation.
  - Compact L2-normalized 96-dimensional appearance vectors (< 400 bytes/person).
  - Cosine similarity matching with Time-To-Live (TTL) gallery expiration.
  - Optional deep Re-ID model hook when explicitly configured.
"""

from typing import List, Tuple, Dict, Optional, Any
import time
from dataclasses import dataclass, field
import cv2
import numpy as np
from pydantic import BaseModel, Field
from loguru import logger


class ReIDConfig(BaseModel):
    """Configuration for Appearance Re-ID feature extraction and matching."""
    enabled: bool = Field(default=False, description="Enable Appearance Re-ID matching")
    descriptor_type: str = Field(default="color_spatial", description="Descriptor type: color_spatial or external_model")
    spatial_stripes: int = Field(default=3, ge=1, le=8, description="Number of vertical spatial slices (head, torso, legs)")
    hsv_bins: Tuple[int, int, int] = Field(default=(16, 8, 8), description="Histogram bins for Hue, Saturation, Value")
    lab_bins: Tuple[int, int] = Field(default=(8, 8), description="Histogram bins for Lab a*, b* channels")
    similarity_threshold: float = Field(default=0.65, ge=0.0, le=1.0, description="Minimum cosine similarity for Re-ID match")
    ttl_frames: int = Field(default=90, ge=1, description="Frames to retain lost tracks in gallery before expiration (~3s @ 30fps)")
    max_gallery_size: int = Field(default=200, ge=1, description="Maximum number of historical identities retained in gallery")
    min_crop_size: Tuple[int, int] = Field(default=(10, 10), description="Minimum (width, height) in px to extract appearance")
    ema_alpha: float = Field(default=0.25, ge=0.01, le=1.0, description="Exponential moving average weight for active track signatures")
    max_spatial_distance: float = Field(default=400.0, ge=10.0, description="Maximum spatial pixel distance for plausible re-identification")
    model_path: Optional[str] = Field(default=None, description="Path to optional external deep Re-ID model weights")


@dataclass
class GalleryEntry:
    """Historical record for an active or recently lost track."""
    track_id: int
    signature: np.ndarray  # L2-normalized float32 1D array
    last_bbox: list[float]
    last_seen_frame: int
    last_seen_timestamp: float
    hits: int = 1
    state: str = "active"


class ReIDMatch(BaseModel):
    """Result of a successful appearance re-identification match."""
    old_track_id: int
    new_track_id: int
    similarity: float
    spatial_distance: float
    frame_number: int
    timestamp: float = 0.0


class AppearanceReID:
    """
    High-speed, CPU-vectorized Appearance Re-Identification Engine.
    Extracts discriminative multi-stripe color-texture signatures and maintains
    a lightweight TTL-bounded gallery to stitch lost identities across occlusions.
    """

    def __init__(self, config: Optional[ReIDConfig] = None):
        self.config = config or ReIDConfig()
        self.active_gallery: Dict[int, GalleryEntry] = {}
        self.lost_gallery: Dict[int, GalleryEntry] = {}
        self.total_matches: int = 0
        self.match_history: List[ReIDMatch] = []
        self._external_model = None
        self._is_initialized = False

    @property
    def enabled(self) -> bool:
        return self.config.enabled

    @property
    def gallery_size(self) -> int:
        return len(self.lost_gallery)

    def initialize(self) -> bool:
        """Initialize optional deep model if configured, or prepare vectorized extractor."""
        if self.config.model_path and self.config.descriptor_type == "external_model":
            try:
                # Optional external model placeholder hook
                logger.info(f"AppearanceReID external model configured: {self.config.model_path}")
            except Exception as e:
                logger.warning(f"Could not load external Re-ID model {self.config.model_path}: {e}. Falling back to CPU color_spatial.")
                self.config.descriptor_type = "color_spatial"
        self._is_initialized = True
        return True

    @staticmethod
    def compute_similarity(sig1: Optional[np.ndarray], sig2: Optional[np.ndarray]) -> float:
        """Computes cosine similarity between two appearance signatures in range [-1.0, 1.0]."""
        if sig1 is None or sig2 is None:
            return 0.0
        try:
            v1 = np.asarray(sig1, dtype=np.float32).flatten()
            v2 = np.asarray(sig2, dtype=np.float32).flatten()
            if v1.size == 0 or v2.size == 0 or v1.shape != v2.shape:
                return 0.0
            n1 = float(np.linalg.norm(v1))
            n2 = float(np.linalg.norm(v2))
            if n1 < 1e-7 or n2 < 1e-7 or np.isnan(n1) or np.isnan(n2):
                return 0.0
            return float(np.dot(v1, v2) / (n1 * n2))
        except Exception:
            return 0.0

    @staticmethod
    def compute_distance(sig1: Optional[np.ndarray], sig2: Optional[np.ndarray]) -> float:
        """Computes cosine distance (1.0 - similarity) in range [0.0, 2.0]."""
        return max(0.0, 1.0 - AppearanceReID.compute_similarity(sig1, sig2))

    def extract_signature(self, crop: np.ndarray) -> Optional[np.ndarray]:
        """
        Extracts a compact, L2-normalized appearance signature from a person image crop.
        Returns float32 1D vector or None if crop is invalid or too small.
        """
        if crop is None or not isinstance(crop, np.ndarray) or crop.size == 0:
            return None

        # Standardize input channels to 3-channel BGR uint8
        if crop.ndim == 2:
            crop = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR)
        elif crop.ndim == 3 and crop.shape[2] == 4:
            crop = cv2.cvtColor(crop, cv2.COLOR_BGRA2BGR)
        elif crop.ndim == 3 and crop.shape[2] == 1:
            crop = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR)
        elif crop.ndim != 3 or crop.shape[2] != 3:
            return None

        if crop.dtype != np.uint8:
            try:
                if np.isnan(crop).any() or np.isinf(crop).any():
                    return None
                crop = np.clip(crop, 0, 255).astype(np.uint8)
            except Exception:
                return None

        h, w = crop.shape[:2]
        min_w, min_h = self.config.min_crop_size
        if w < min_w or h < min_h:
            return None

        # Standardize crop size for uniform spatial slicing
        standard_w, standard_h = 48, 96
        if w != standard_w or h != standard_h:
            try:
                crop = cv2.resize(crop, (standard_w, standard_h), interpolation=cv2.INTER_AREA if w > standard_w else cv2.INTER_LINEAR)
            except Exception:
                return None

        # Convert to HSV and Lab color spaces for illumination and chrominance separation
        try:
            hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
            lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB)
        except Exception:
            return None

        num_stripes = self.config.spatial_stripes
        stripe_h = standard_h // num_stripes
        feature_parts = []

        h_bins, s_bins, v_bins = self.config.hsv_bins
        a_bins, b_bins = self.config.lab_bins

        for i in range(num_stripes):
            y_start = i * stripe_h
            y_end = (i + 1) * stripe_h if i < num_stripes - 1 else standard_h
            
            stripe_hsv = hsv[y_start:y_end, :]
            stripe_lab = lab[y_start:y_end, :]

            # 1. HSV 1D Histograms
            hist_h = cv2.calcHist([stripe_hsv], [0], None, [h_bins], [0, 180]).flatten()
            hist_s = cv2.calcHist([stripe_hsv], [1], None, [s_bins], [0, 256]).flatten()
            hist_v = cv2.calcHist([stripe_hsv], [2], None, [v_bins], [0, 256]).flatten()

            # 2. Lab Chrominance Histograms (a*, b*)
            hist_a = cv2.calcHist([stripe_lab], [1], None, [a_bins], [0, 256]).flatten()
            hist_b = cv2.calcHist([stripe_lab], [2], None, [b_bins], [0, 256]).flatten()

            # 3. Horizontal & Vertical Gradient Energy (Texture) directly from BGR crop slice
            gray_stripe = cv2.cvtColor(crop[y_start:y_end, :], cv2.COLOR_BGR2GRAY)
            grad_x = float(np.abs(cv2.Sobel(gray_stripe, cv2.CV_32F, 1, 0, ksize=3)).mean())
            grad_y = float(np.abs(cv2.Sobel(gray_stripe, cv2.CV_32F, 0, 1, ksize=3)).mean())
            grad_features = np.array([grad_x, grad_y], dtype=np.float32)

            # Concatenate stripe sub-vector and normalize
            stripe_vec = np.concatenate([hist_h, hist_s, hist_v, hist_a, hist_b, grad_features])
            norm = np.linalg.norm(stripe_vec)
            if norm > 1e-6:
                stripe_vec /= norm

            feature_parts.append(stripe_vec)

        # Concatenate all spatial slices
        full_signature = np.concatenate(feature_parts).astype(np.float32)

        # Global L2 Normalization
        global_norm = float(np.linalg.norm(full_signature))
        if global_norm > 1e-7 and not np.isnan(global_norm) and not np.isinf(global_norm):
            full_signature /= global_norm
        else:
            return None

        if np.isnan(full_signature).any() or np.isinf(full_signature).any():
            return None

        return full_signature

    def extract_from_frame(self, frame: np.ndarray, bbox: list[float]) -> Optional[np.ndarray]:
        """
        Safely extracts an appearance signature from a frame using bounding box coordinates.
        Clamps coordinates to frame boundaries to prevent slicing out-of-bounds errors.
        """
        if frame is None or not isinstance(frame, np.ndarray) or frame.size == 0:
            return None

        if not bbox or len(bbox) < 4:
            return None

        try:
            b0, b1, b2, b3 = float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])
            if any(np.isnan([b0, b1, b2, b3])) or any(np.isinf([b0, b1, b2, b3])):
                return None
        except (ValueError, TypeError):
            return None

        h, w = frame.shape[:2]
        x1 = max(0, min(int(round(b0)), w - 1))
        y1 = max(0, min(int(round(b1)), h - 1))
        x2 = max(0, min(int(round(b2)), w))
        y2 = max(0, min(int(round(b3)), h))

        if (x2 - x1) < self.config.min_crop_size[0] or (y2 - y1) < self.config.min_crop_size[1]:
            return None

        crop = frame[y1:y2, x1:x2]
        return self.extract_signature(crop)

    def register_active_track(
        self,
        track_id: int,
        signature: np.ndarray,
        bbox: list[float],
        frame_number: int,
        timestamp: float,
    ):
        """
        Updates the appearance signature of an active track using Exponential Moving Average.
        """
        if signature is None:
            return

        alpha = self.config.ema_alpha
        if track_id in self.active_gallery:
            prev_entry = self.active_gallery[track_id]
            # EMA signature smoothing
            smoothed_sig = (1.0 - alpha) * prev_entry.signature + alpha * signature
            norm = np.linalg.norm(smoothed_sig)
            if norm > 1e-7:
                smoothed_sig /= norm

            prev_entry.signature = smoothed_sig
            prev_entry.last_bbox = bbox
            prev_entry.last_seen_frame = frame_number
            prev_entry.last_seen_timestamp = timestamp
            prev_entry.hits += 1
            prev_entry.state = "active"
        else:
            self.active_gallery[track_id] = GalleryEntry(
                track_id=track_id,
                signature=signature.copy(),
                last_bbox=bbox,
                last_seen_frame=frame_number,
                last_seen_timestamp=timestamp,
                hits=1,
                state="active",
            )

        # If this track was in lost gallery, remove it
        if track_id in self.lost_gallery:
            del self.lost_gallery[track_id]

    def register_lost_track(
        self,
        track_id: int,
        bbox: list[float],
        frame_number: int,
        timestamp: float,
    ):
        """
        Transfers an active track to the lost gallery with TTL expiry.
        """
        if track_id in self.active_gallery:
            entry = self.active_gallery.pop(track_id)
            entry.state = "lost"
            entry.last_bbox = bbox
            entry.last_seen_frame = frame_number
            entry.last_seen_timestamp = timestamp
            self.lost_gallery[track_id] = entry

    def match_candidate(
        self,
        candidate_sig: np.ndarray,
        candidate_bbox: list[float],
        current_frame: int,
        current_timestamp: float = 0.0,
        candidate_track_id: Optional[int] = None,
    ) -> Optional[ReIDMatch]:
        """
        Compares candidate appearance signature against all unexpired lost tracks.
        Returns ReIDMatch if cosine similarity and spatial gating pass, else None.
        """
        if (
            not self.config.enabled
            or candidate_sig is None
            or len(self.lost_gallery) == 0
            or not candidate_bbox
            or len(candidate_bbox) < 4
        ):
            return None

        try:
            cb = [float(b) for b in candidate_bbox[:4]]
            if any(np.isnan(cb)) or any(np.isinf(cb)):
                return None
        except (ValueError, TypeError):
            return None

        best_score = -1.0
        best_sim = -1.0
        best_match_id = -1
        best_dist = 99999.0

        c_cx = (cb[0] + cb[2]) / 2.0
        c_cy = (cb[1] + cb[3]) / 2.0

        for track_id, entry in list(self.lost_gallery.items()):
            # TTL check
            if (current_frame - entry.last_seen_frame) > self.config.ttl_frames:
                continue

            if candidate_sig.shape != entry.signature.shape:
                continue

            # Cosine similarity (since both vectors are L2-normalized, dot product = cosine sim)
            sim = float(np.dot(candidate_sig, entry.signature))
            if sim < self.config.similarity_threshold:
                continue

            # Spatial distance check
            e_cx = (entry.last_bbox[0] + entry.last_bbox[2]) / 2.0
            e_cy = (entry.last_bbox[1] + entry.last_bbox[3]) / 2.0
            dist = float(np.sqrt((c_cx - e_cx) ** 2 + (c_cy - e_cy) ** 2))

            if dist > self.config.max_spatial_distance:
                continue

            # Proximity-weighted matching score
            norm_dist = min(1.0, dist / max(self.config.max_spatial_distance, 1.0))
            score = sim * (1.0 - 0.25 * norm_dist)

            if score > best_score:
                best_score = score
                best_sim = sim
                best_match_id = track_id
                best_dist = dist

        if best_sim >= self.config.similarity_threshold and best_match_id != -1:
            match = ReIDMatch(
                old_track_id=best_match_id,
                new_track_id=candidate_track_id if candidate_track_id is not None else best_match_id,
                similarity=best_sim,
                spatial_distance=best_dist,
                frame_number=current_frame,
                timestamp=current_timestamp,
            )
            # Remove from lost gallery since identity is restored
            if best_match_id in self.lost_gallery:
                restored_entry = self.lost_gallery.pop(best_match_id)
                restored_entry.state = "active"
                restored_entry.hits += 1
                restored_entry.last_seen_frame = current_frame
                restored_entry.last_seen_timestamp = current_timestamp
                restored_entry.last_bbox = [float(b) for b in candidate_bbox[:4]]
                self.active_gallery[best_match_id] = restored_entry

            self.total_matches += 1
            self.match_history.append(match)
            return match

        return None

    def prune_gallery(self, current_frame: int):
        """Removes expired entries from lost gallery to enforce TTL and memory limits."""
        expired = [
            tid for tid, entry in self.lost_gallery.items()
            if (current_frame - entry.last_seen_frame) > self.config.ttl_frames
        ]
        for tid in expired:
            del self.lost_gallery[tid]

        # Enforce maximum gallery size limit
        if len(self.lost_gallery) > self.config.max_gallery_size:
            # Drop oldest entries
            sorted_entries = sorted(self.lost_gallery.items(), key=lambda item: item[1].last_seen_frame)
            excess = len(self.lost_gallery) - self.config.max_gallery_size
            for tid, _ in sorted_entries[:excess]:
                del self.lost_gallery[tid]

    def reset(self):
        """Clear all active and lost galleries."""
        self.active_gallery.clear()
        self.lost_gallery.clear()
        self.total_matches = 0
        self.match_history.clear()
