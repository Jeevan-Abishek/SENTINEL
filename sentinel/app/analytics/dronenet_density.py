"""
DroneNet / Self-ONN Inspired Multi-Scale Crowd Density Map Estimator for SENTINEL.

Implements concepts from:
  "DroneNet: Crowd Density Estimation using Self-ONNs for Drones" (arXiv:2211.07137v5)
Features:
  1. Optional 3-column Self-ONN PyTorch network (q=3 in layer 1, q=5 in layers 2-4, 9x9/7x7/5x5 kernels + Tanh + 1x1 ReLU).
  2. Lightweight CPU multi-scale Gaussian receptive-field density map synthesis (sigma=7.0 aerial / sigma=15.0 wide)
     with Self-ONN-inspired 3-column non-linear dense-cluster residual estimation for heavily occluded crowds.
  3. Exact benchmark evaluation metrics from Section 4.1: MAE, GAME (4x4 / L=4 16 patches), SSIM, and PSNR.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import math

import cv2
import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:  # pragma: no cover
    torch = None
    nn = None


@dataclass
class DroneNetConfig:
    """Configuration for DroneNet multi-scale crowd density estimation."""

    sigma: float = 7.0  # 7.0 for dense aerial/drone heads; 15.0 for wider medium scenes
    map_width: int = 160
    map_height: int = 90
    grid_rows: int = 4  # GAME 4x4 grid (16 patches, paper Section 4.1)
    grid_cols: int = 4
    residual_weight: float = 0.30
    max_residual_fraction: float = 0.65  # Cap cluster residual relative to baseline to avoid sky/noise drift
    checkpoint_path: str = "sentinel/data/models/dronenet_selfonn.pt"


@dataclass
class DroneNetEstimationResult:
    """Output from multi-scale DroneNet density map estimation & detection cross-check."""

    density_map: np.ndarray  # Float32 (map_height, map_width), integral == density_count
    det_count: int
    density_count: float
    hybrid_count: int
    residual_count: float
    peak_density: float
    sigma_used: float
    grid_4x4_counts: List[List[float]] = field(default_factory=list)
    used_selfonn_weights: bool = False


@dataclass
class DroneNetMetricsResult:
    """Paper-standard evaluation metrics: MAE, GAME (4x4), SSIM, PSNR."""

    pred_count: float
    gt_count: float
    mae: float
    game_4x4: float
    ssim: float
    psnr: float


if torch is not None and nn is not None:

    class SelfONN2d(nn.Module):
        """Self-Organized Operational Neural Network 2D layer with q-order polynomial nodal expansion."""

        def __init__(self, in_channels: int, out_channels: int, kernel_size: int, q: int = 3, padding: int = 0):
            super().__init__()
            self.q = max(1, int(q))
            self.convs = nn.ModuleList(
                [
                    nn.Conv2d(in_channels, out_channels, kernel_size=kernel_size, padding=padding, bias=(i == 0))
                    for i in range(self.q)
                ]
            )

        def forward(self, x: "torch.Tensor") -> "torch.Tensor":
            # Clamp bounded input safely and evaluate sum_{k=1..q} Conv_k(x^k)
            x_clamped = torch.clamp(x, -1.0, 1.0)
            out = self.convs[0](x_clamped)
            if self.q > 1:
                x_pow = x_clamped
                for k in range(1, self.q):
                    x_pow = x_pow * x_clamped
                    out = out + self.convs[k](x_pow)
            return out


    class DroneNetSelfONN(nn.Module):
        """
        3-Column Multi-Scale Self-ONN Architecture (arXiv:2211.07137v5 Fig. 1).
        Column 1 (Large): 9x9 (q=3) -> 7x7 (q=5) -> 7x7 (q=5) -> 7x7 (q=5)
        Column 2 (Med)  : 7x7 (q=3) -> 5x5 (q=5) -> 5x5 (q=5) -> 5x5 (q=5)
        Column 3 (Small): 5x5 (q=3) -> 3x3 (q=5) -> 3x3 (q=5) -> 3x3 (q=5)
        Fusion: concat -> 1x1 Conv -> ReLU
        """

        def __init__(self, in_channels: int = 3):
            super().__init__()
            self.col_large = self._make_column(in_channels, first_k=9, rest_k=7)
            self.col_med = self._make_column(in_channels, first_k=7, rest_k=5)
            self.col_small = self._make_column(in_channels, first_k=5, rest_k=3)
            self.fuse = nn.Sequential(
                nn.Conv2d(24, 1, kernel_size=1),
                nn.ReLU(inplace=True),
            )

        @staticmethod
        def _make_column(in_ch: int, first_k: int, rest_k: int) -> "nn.Sequential":
            return nn.Sequential(
                SelfONN2d(in_ch, 16, kernel_size=first_k, q=3, padding=first_k // 2),
                nn.Tanh(),
                SelfONN2d(16, 32, kernel_size=rest_k, q=5, padding=rest_k // 2),
                nn.Tanh(),
                SelfONN2d(32, 16, kernel_size=rest_k, q=5, padding=rest_k // 2),
                nn.Tanh(),
                SelfONN2d(16, 8, kernel_size=rest_k, q=5, padding=rest_k // 2),
                nn.Tanh(),
            )

        def forward(self, x: "torch.Tensor") -> "torch.Tensor":
            f1 = self.col_large(x)
            f2 = self.col_med(x)
            f3 = self.col_small(x)
            return self.fuse(torch.cat([f1, f2, f3], dim=1))


def generate_gaussian_density_map(
    points: Sequence[Tuple[float, float]],
    height: int,
    width: int,
    sigma: float = 7.0,
) -> np.ndarray:
    """
    Generate ground-truth / reference Gaussian crowd density map per DroneNet Eq. (1):
      D(x) = sum_i delta(x - x_i) * G_sigma(x)
    Normalized so sum(D) equals len(valid_points).
    """
    h = max(1, int(height))
    w = max(1, int(width))
    density = np.zeros((h, w), dtype=np.float32)
    if not points:
        return density

    valid_cnt = 0
    for pt in points:
        if pt is None or len(pt) < 2:
            continue
        px, py = float(pt[0]), float(pt[1])
        if not (np.isfinite(px) and np.isfinite(py)):
            continue
        ix = min(w - 1, max(0, int(round(px))))
        iy = min(h - 1, max(0, int(round(py))))
        density[iy, ix] += 1.0
        valid_cnt += 1

    if valid_cnt == 0:
        return density

    sig = max(0.6, float(sigma))
    ksize = int(max(3, 2 * round(3.0 * sig) + 1))
    blurred = cv2.GaussianBlur(density, (ksize, ksize), sigmaX=sig, sigmaY=sig, borderType=cv2.BORDER_REPLICATE)
    # Preserve exact count conservation after boundary truncation
    cur_sum = float(np.sum(blurred))
    if cur_sum > 1e-8:
        blurred *= float(valid_cnt) / cur_sum
    return blurred.astype(np.float32)


def compute_mae(pred_counts: Sequence[float] | float, gt_counts: Sequence[float] | float) -> float:
    """Compute Mean Absolute Error: MAE = (1/N) * sum(|e_n - g_n|) per DroneNet Eq. (3)."""
    p = np.atleast_1d(np.asarray(pred_counts, dtype=np.float64))
    g = np.atleast_1d(np.asarray(gt_counts, dtype=np.float64))
    if p.size == 0 or g.size == 0:
        return 0.0
    n = min(p.size, g.size)
    return float(np.mean(np.abs(p[:n] - g[:n])))


def compute_game(
    pred_map: np.ndarray,
    gt_map: np.ndarray,
    grid_rows: int = 4,
    grid_cols: int = 4,
) -> float:
    """
    Compute Grid Average Mean Error (GAME) per DroneNet Eq. (4) with 4x4 spatial grid (16 patches).
    Measures both total count accuracy and spatial localization fidelity across patches.
    """
    pm = np.asarray(pred_map, dtype=np.float64)
    gm = np.asarray(gt_map, dtype=np.float64)
    if pm.shape != gm.shape:
        gm = cv2.resize(gm, (pm.shape[1], pm.shape[0]), interpolation=cv2.INTER_AREA)
        gm_sum = float(np.sum(gt_map))
        cur_sum = float(np.sum(gm))
        if cur_sum > 1e-8 and gm_sum > 0:
            gm *= gm_sum / cur_sum

    h, w = pm.shape[:2]
    rows = max(1, int(grid_rows))
    cols = max(1, int(grid_cols))
    y_edges = np.linspace(0, h, rows + 1, dtype=int)
    x_edges = np.linspace(0, w, cols + 1, dtype=int)

    total_err = 0.0
    for r in range(rows):
        for c in range(cols):
            p_cell = float(np.sum(pm[y_edges[r] : y_edges[r + 1], x_edges[c] : x_edges[c + 1]]))
            g_cell = float(np.sum(gm[y_edges[r] : y_edges[r + 1], x_edges[c] : x_edges[c + 1]]))
            total_err += abs(p_cell - g_cell)
    return float(total_err)


def compute_ssim(pred_map: np.ndarray, gt_map: np.ndarray) -> float:
    """Compute Structural Similarity Index (SSIM) per DroneNet Eq. (5) on density maps."""
    x = np.asarray(pred_map, dtype=np.float64)
    y = np.asarray(gt_map, dtype=np.float64)
    if x.shape != y.shape:
        y = cv2.resize(y, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_AREA)

    max_val = max(float(np.max(x)), float(np.max(y)))
    if max_val <= 1e-12:
        return 1.0

    # Normalize to [0, 1] so C1/C2 constants stay numerically well-conditioned on sparse maps
    x_n = x / max_val
    y_n = y / max_val
    c1 = 0.01 ** 2
    c2 = 0.03 ** 2

    mu_x = cv2.GaussianBlur(x_n, (11, 11), 1.5)
    mu_y = cv2.GaussianBlur(y_n, (11, 11), 1.5)
    sigma_x2 = np.maximum(0.0, cv2.GaussianBlur(x_n * x_n, (11, 11), 1.5) - mu_x * mu_x)
    sigma_y2 = np.maximum(0.0, cv2.GaussianBlur(y_n * y_n, (11, 11), 1.5) - mu_y * mu_y)
    sigma_xy = cv2.GaussianBlur(x_n * y_n, (11, 11), 1.5) - mu_x * mu_y

    num = (2.0 * mu_x * mu_y + c1) * (2.0 * sigma_xy + c2)
    den = (mu_x * mu_x + mu_y * mu_y + c1) * (sigma_x2 + sigma_y2 + c2)
    ssim_map = num / np.maximum(den, 1e-12)
    return float(np.clip(np.mean(ssim_map), -1.0, 1.0))


def compute_psnr(pred_map: np.ndarray, gt_map: np.ndarray, data_range: Optional[float] = None) -> float:
    """Compute Peak Signal-to-Noise Ratio (PSNR) per DroneNet Eq. (6) on density maps."""
    x = np.asarray(pred_map, dtype=np.float64)
    y = np.asarray(gt_map, dtype=np.float64)
    if x.shape != y.shape:
        y = cv2.resize(y, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_AREA)

    mse = float(np.mean((x - y) ** 2))
    if mse <= 1e-12:
        return 100.0
    max_i = float(data_range) if data_range is not None else max(float(np.max(x)), float(np.max(y)), 1.0)
    return float(10.0 * math.log10((max_i ** 2) / mse))


def evaluate_density_map(
    pred_map: np.ndarray,
    gt_points_or_map: Sequence[Tuple[float, float]] | np.ndarray,
    sigma: float = 7.0,
    grid_rows: int = 4,
    grid_cols: int = 4,
) -> DroneNetMetricsResult:
    """Evaluate predicted density map against ground-truth points or GT density map."""
    pm = np.asarray(pred_map, dtype=np.float32)
    h, w = pm.shape[:2]
    if isinstance(gt_points_or_map, np.ndarray) and gt_points_or_map.ndim == 2:
        gm = gt_points_or_map.astype(np.float32)
    else:
        gm = generate_gaussian_density_map(gt_points_or_map, height=h, width=w, sigma=sigma)

    pred_cnt = float(np.sum(pm))
    gt_cnt = float(np.sum(gm))
    return DroneNetMetricsResult(
        pred_count=pred_cnt,
        gt_count=gt_cnt,
        mae=compute_mae(pred_cnt, gt_cnt),
        game_4x4=compute_game(pm, gm, grid_rows=grid_rows, grid_cols=grid_cols),
        ssim=compute_ssim(pm, gm),
        psnr=compute_psnr(pm, gm),
    )


def colorize_density_map(
    density_map: np.ndarray,
    frame_bgr: Optional[np.ndarray] = None,
    alpha: float = 0.45,
) -> np.ndarray:
    """Render an intuitive colorized BGR heatmap overlay (for Live Monitoring & Density Heatmap)."""
    dm = np.asarray(density_map, dtype=np.float32)
    dmax = float(np.max(dm)) if dm.size > 0 else 0.0
    if dmax <= 1e-8:
        norm = np.zeros(dm.shape, dtype=np.uint8)
    else:
        norm = np.clip((dm / dmax) * 255.0, 0, 255).astype(np.uint8)

    cmap = cv2.COLORMAP_TURBO if hasattr(cv2, "COLORMAP_TURBO") else cv2.COLORMAP_JET
    heat = cv2.applyColorMap(norm, cmap)
    if frame_bgr is None:
        return heat

    fh, fw = frame_bgr.shape[:2]
    heat_resized = cv2.resize(heat, (fw, fh), interpolation=cv2.INTER_LINEAR)
    mask = cv2.resize(norm, (fw, fh), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    # Keep background clear where density is near zero; highlight concentrated crowd hot-spots
    blend_alpha = np.clip(mask * float(alpha) * 1.35, 0.0, 0.65)[:, :, None]
    blended = (frame_bgr.astype(np.float32) * (1.0 - blend_alpha)) + (heat_resized.astype(np.float32) * blend_alpha)
    return np.clip(blended, 0, 255).astype(np.uint8)


class DroneNetDensityEstimator:
    """
    Lightweight multi-scale aerial/rally crowd density estimator integrating DroneNet principles
    into SENTINEL's CPU-friendly pipeline alongside YOLOv8 + Multi-Scale Slicing.
    """

    def __init__(self, config: Optional[DroneNetConfig] = None):
        self.config = config or DroneNetConfig()
        self._torch_model = None
        self._load_optional_checkpoint()

    def _load_optional_checkpoint(self):
        """Load trained DroneNet Self-ONN weights only if checkpoint file exists on disk."""
        if torch is None:
            return
        from pathlib import Path

        ckpt = Path(self.config.checkpoint_path)
        if not ckpt.exists():
            return
        try:
            model = DroneNetSelfONN(in_channels=3)
            state = torch.load(str(ckpt), map_location="cpu", weights_only=True)
            model.load_state_dict(state)
            model.eval()
            self._torch_model = model
        except Exception:
            self._torch_model = None

    def _grid_4x4_sums(self, density_map: np.ndarray) -> List[List[float]]:
        h, w = density_map.shape[:2]
        y_edges = np.linspace(0, h, self.config.grid_rows + 1, dtype=int)
        x_edges = np.linspace(0, w, self.config.grid_cols + 1, dtype=int)
        grid = []
        for r in range(self.config.grid_rows):
            row_vals = []
            for c in range(self.config.grid_cols):
                row_vals.append(
                    round(float(np.sum(density_map[y_edges[r] : y_edges[r + 1], x_edges[c] : x_edges[c + 1]])), 2)
                )
            grid.append(row_vals)
        return grid

    def _compute_multiscale_texture_residual(
        self,
        frame_bgr: np.ndarray,
        det_density_map: np.ndarray,
        det_count: int,
    ) -> np.ndarray:
        """
        3-column multi-scale receptive-field (small/med/large) Self-ONN-inspired non-linear response
        estimating unresolved crowd heads immediately adjacent to detected clusters without firing on
        empty sky, flat pavement, or banners.
        """
        mh, mw = det_density_map.shape[:2]
        residual = np.zeros((mh, mw), dtype=np.float32)
        if frame_bgr is None or det_count < 8:
            return residual

        small = cv2.resize(frame_bgr, (mw, mh), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB)
        l_ch = lab[:, :, 0].astype(np.float32) / 255.0

        # Suppress top 12% horizon/watermark strip
        valid_mask = np.ones((mh, mw), dtype=np.float32)
        valid_mask[: max(1, int(mh * 0.10)), :] = 0.0

        # Crowd neighborhood halo around active YOLOv8 detections (avoids false positives on distant scenery)
        halo_k = max(5, int(round(min(mh, mw) * 0.18)) | 1)
        crowd_halo = cv2.GaussianBlur((det_density_map > 1e-4).astype(np.float32), (halo_k, halo_k), 0)
        crowd_halo = np.clip(crowd_halo * 2.5, 0.0, 1.0)

        # Unresolved zone: inside crowd halo where det_density_map has sparse/missed gaps
        unboxed_mask = crowd_halo * np.clip(1.0 - (det_density_map / max(float(np.max(det_density_map)), 1e-4)), 0.0, 1.0)

        # 3-column Difference-of-Gaussians (small / medium / large head texture scales) + Tanh saturation
        g1 = np.abs(cv2.GaussianBlur(l_ch, (3, 3), 0.7) - cv2.GaussianBlur(l_ch, (7, 7), 1.6))
        g2 = np.abs(cv2.GaussianBlur(l_ch, (5, 5), 1.1) - cv2.GaussianBlur(l_ch, (11, 11), 2.6))
        g3 = np.abs(cv2.GaussianBlur(l_ch, (7, 7), 1.5) - cv2.GaussianBlur(l_ch, (15, 15), 3.6))
        fused = np.tanh((0.45 * g1 + 0.35 * g2 + 0.20 * g3) * 4.5)

        raw_res = np.maximum(0.0, fused - 0.14) * unboxed_mask * valid_mask
        raw_sum = float(np.sum(raw_res))
        if raw_sum <= 1e-6:
            return residual

        # Normalize conservatively relative to detected cluster density
        target_cap = float(det_count) * float(self.config.residual_weight)
        max_cap = float(det_count) * float(self.config.max_residual_fraction)
        scaled_sum = min(max_cap, raw_sum * 0.04, target_cap)
        residual = raw_res * (scaled_sum / raw_sum)
        return residual.astype(np.float32)

    def estimate_from_detections(
        self,
        frame_bgr: Optional[np.ndarray],
        boxes_xyxy: Sequence[Sequence[float]],
        frame_shape: Optional[Tuple[int, int]] = None,
        sigma: Optional[float] = None,
    ) -> DroneNetEstimationResult:
        """
        Synthesize multi-scale Gaussian density map D(x, y) and cross-checked hybrid headcount
        from active YOLOv8 detections plus optional Self-ONN weights / unresolved-cluster residual.
        """
        eff_sigma = float(sigma) if sigma is not None else float(self.config.sigma)
        mh, mw = int(self.config.map_height), int(self.config.map_width)

        if frame_shape is not None and frame_shape[0] > 0 and frame_shape[1] > 0:
            fh, fw = int(frame_shape[0]), int(frame_shape[1])
        elif frame_bgr is not None:
            fh, fw = frame_bgr.shape[:2]
        else:
            fh, fw = mh, mw

        # If trained DroneNet Self-ONN weights exist, run native neural density inference
        if self._torch_model is not None and frame_bgr is not None and torch is not None:
            try:
                inp = cv2.resize(frame_bgr, (640, 360), interpolation=cv2.INTER_AREA)
                inp_rgb = cv2.cvtColor(inp, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
                tensor = torch.from_numpy((inp_rgb - 0.5) / 0.5).permute(2, 0, 1).unsqueeze(0)
                with torch.no_grad():
                    pred = self._torch_model(tensor).squeeze().cpu().numpy().astype(np.float32)
                pred_resized = cv2.resize(pred, (mw, mh), interpolation=cv2.INTER_AREA)
                orig_sum = float(np.sum(pred))
                cur_sum = float(np.sum(pred_resized))
                if cur_sum > 1e-6 and orig_sum > 0:
                    pred_resized *= orig_sum / cur_sum
                d_cnt = float(np.sum(pred_resized))
                det_cnt = len(boxes_xyxy)
                return DroneNetEstimationResult(
                    density_map=pred_resized,
                    det_count=det_cnt,
                    density_count=d_cnt,
                    hybrid_count=max(det_cnt, int(round(d_cnt))),
                    residual_count=max(0.0, d_cnt - det_cnt),
                    peak_density=float(np.max(pred_resized)) if pred_resized.size else 0.0,
                    sigma_used=eff_sigma,
                    grid_4x4_counts=self._grid_4x4_sums(pred_resized),
                    used_selfonn_weights=True,
                )
            except Exception:
                pass

        # Convert bounding boxes to head/upper-body centers in map grid space
        sx = float(mw) / max(float(fw), 1.0)
        sy = float(mh) / max(float(fh), 1.0)
        head_points: List[Tuple[float, float]] = []
        for b in boxes_xyxy:
            if b is None or len(b) < 4:
                continue
            x1, y1, x2, y2 = float(b[0]), float(b[1]), float(b[2]), float(b[3])
            cx = ((x1 + x2) * 0.5) * sx
            hy = (y1 + 0.28 * max(0.0, y2 - y1)) * sy
            head_points.append((cx, hy))

        det_cnt = len(head_points)
        # Scale sigma proportionally onto map grid, blending 3 receptive-field scales (0.6x, 1.0x, 1.5x)
        grid_sigma = max(0.8, eff_sigma * sx)
        d_small = generate_gaussian_density_map(head_points, mh, mw, sigma=max(0.6, grid_sigma * 0.6))
        d_med = generate_gaussian_density_map(head_points, mh, mw, sigma=grid_sigma)
        d_large = generate_gaussian_density_map(head_points, mh, mw, sigma=grid_sigma * 1.5)
        det_density_map = (0.45 * d_small + 0.35 * d_med + 0.20 * d_large).astype(np.float32)

        residual_map = self._compute_multiscale_texture_residual(frame_bgr, det_density_map, det_cnt)
        total_map = (det_density_map + residual_map).astype(np.float32)
        d_cnt = float(np.sum(total_map))
        res_cnt = float(np.sum(residual_map))

        return DroneNetEstimationResult(
            density_map=total_map,
            det_count=det_cnt,
            density_count=d_cnt,
            hybrid_count=max(det_cnt, int(round(d_cnt))),
            residual_count=res_cnt,
            peak_density=float(np.max(total_map)) if total_map.size else 0.0,
            sigma_used=eff_sigma,
            grid_4x4_counts=self._grid_4x4_sums(total_map),
            used_selfonn_weights=False,
        )
