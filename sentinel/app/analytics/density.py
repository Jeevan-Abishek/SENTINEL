"""
Crowd Density Estimation & Trend Prediction Module for SENTINEL.
Computes ground crowd density (people/m²), spatial heat grid distributions,
density rate-of-change (d(density)/dt), and 5-minute predictive forward trends.
"""

from typing import List, Optional, Tuple, Dict, Any
import numpy as np
from loguru import logger

from app.analytics.models import (
    DensityResult,
    DensityGrid,
    DensityAnalyzer,
    AnalyticsConfig,
    AnalyticsContext,
)
from app.tracking.models import Track


def calculate_zone_density(count: int, area_sqm: Optional[float] = None, fallback_area: float = 100.0) -> float:
    """Compute physical ground density in people/m² with safe area fallback."""
    valid_count = max(0, int(count)) if np.isfinite(count) else 0
    area = area_sqm if (area_sqm is not None and np.isfinite(area_sqm) and area_sqm > 0) else fallback_area
    area = area if (np.isfinite(area) and area > 0) else 100.0
    return round(float(valid_count / max(area, 0.1)), 3)


def calculate_density_rate_of_change(
    history: List[Tuple[float, float]], 
    min_dt_seconds: float = 0.05
) -> float:
    """
    Compute rate-of-change in persons/(m² * min) from a rolling timestamp-density history.
    history: [(timestamp, density), ...]
    """
    if not history or not isinstance(history, (list, tuple)) or len(history) < 2:
        return 0.0
    valid_points = [
        (float(p[0]), float(p[1]))
        for p in history
        if isinstance(p, (tuple, list)) and len(p) >= 2 and p[0] is not None and p[1] is not None
        and np.isfinite(p[0]) and np.isfinite(p[1])
    ]
    if len(valid_points) < 2:
        return 0.0
    t0, d0 = valid_points[0]
    t1, d1 = valid_points[-1]
    dt = t1 - t0
    if dt < min_dt_seconds:
        return 0.0
    rate_per_sec = (d1 - d0) / dt
    res = rate_per_sec * 60.0
    if not np.isfinite(res):
        return 0.0
    return round(float(res), 4)


def project_density_trend(
    current_density: float, 
    rate_per_min: float, 
    horizon_minutes: float = 5.0
) -> float:
    """Linear predictive forward horizon projection at t + horizon_minutes."""
    if not (np.isfinite(current_density) and np.isfinite(rate_per_min)):
        return 0.0
    projected = current_density + (rate_per_min * horizon_minutes)
    return max(0.0, round(float(projected), 3))


def estimate_lead_time_to_threshold(
    current_density: float,
    rate_per_min: float,
    threshold: float = 3.0,
    horizon_minutes: float = 5.0,
) -> Optional[float]:
    """Estimate advance minutes until density breaches critical threshold."""
    if not (np.isfinite(current_density) and np.isfinite(rate_per_min) and np.isfinite(threshold)):
        return None
    if current_density >= threshold:
        return 0.0
    if rate_per_min <= 0.01:
        return None
    time_min = (threshold - current_density) / rate_per_min
    if 0.0 < time_min <= horizon_minutes:
        return round(float(time_min), 1)
    return None


class DensityEstimator:
    """
    High-accuracy ground-plane crowd density estimator.
    Seamlessly integrates calibrated ground polygons, homography coordinates,
    and rolling trend-based forward forecasting.
    """

    def __init__(self, config: Optional[AnalyticsConfig] = None):
        if config is None:
            config = AnalyticsConfig()
        self.config = config
        self.analyzer = DensityAnalyzer(config)

    def estimate(
        self,
        tracks: List[Any],
        context: AnalyticsContext,
        frame_rate: float = 30.0,
        area_sqm: Optional[float] = None,
    ) -> DensityResult:
        """Estimate crowd density for the given context and active tracks."""
        if area_sqm is not None:
            context.area_sqm = area_sqm
        return self.analyzer.compute_density(tracks, context, frame_rate)

    def compute_density(
        self,
        tracks: List[Any],
        context: AnalyticsContext,
        frame_rate: float = 30.0,
        area_sqm: Optional[float] = None,
    ) -> DensityResult:
        """Alias for estimate()."""
        return self.estimate(tracks, context, frame_rate, area_sqm)

    def get_normalized_risk_score(
        self,
        max_density: float,
        warning_thresh: float = 3.0,
        critical_thresh: float = 5.0,
    ) -> float:
        """Returns normalized 0.0 - 1.0 density risk score."""
        if max_density <= 0:
            return 0.0
        score = min(100.0, (max_density ** 1.5) * 8.0)
        return round(score / 100.0, 4)

    def reset(self):
        """Reset internal history and state."""
        if hasattr(self.analyzer, "reset"):
            self.analyzer.reset()


from app.analytics.dronenet_density import (
    DroneNetConfig,
    DroneNetDensityEstimator,
    DroneNetEstimationResult,
    DroneNetMetricsResult,
    colorize_density_map,
    compute_game,
    compute_mae,
    compute_psnr,
    compute_ssim,
    evaluate_density_map,
    generate_gaussian_density_map,
)


__all__ = [
    "DensityEstimator",
    "DensityAnalyzer",
    "calculate_zone_density",
    "calculate_density_rate_of_change",
    "project_density_trend",
    "estimate_lead_time_to_threshold",
    "DroneNetConfig",
    "DroneNetDensityEstimator",
    "DroneNetEstimationResult",
    "DroneNetMetricsResult",
    "generate_gaussian_density_map",
    "evaluate_density_map",
    "colorize_density_map",
    "compute_mae",
    "compute_game",
    "compute_ssim",
    "compute_psnr",
]
