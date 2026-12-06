"""
SENTINEL Root Configuration Module
Provides direct access to application settings:
    from config import settings, Settings, get_settings
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "SENTINEL"
    app_env: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./sentinel.db",
        description="Database connection URL",
    )
    database_pool_size: int = 10
    database_max_overflow: int = 20

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    secret_key: str = Field(
        default="sentinel-dev-secret-key-change-in-production",
        description="Secret key for JWT tokens",
    )
    access_token_expire_minutes: int = 30

    # Dashboard
    dashboard_host: str = "0.0.0.0"
    dashboard_port: int = 8501

    # Video Processing & Elevated Surveillance Camera Detection Defaults
    default_confidence_threshold: float = 0.15
    default_iou_threshold: float = 0.45
    dense_crowd_slicing_enabled: bool = True
    dense_crowd_confidence_threshold: float = 0.07
    dense_crowd_iou_threshold: float = 0.45
    dense_crowd_slicing_trigger_max: int = 1000
    max_detections_per_frame: int = 1000
    frame_skip: int = 1
    processing_width: int = 1280
    processing_height: int = 720
    clahe_enabled: bool = True
    clahe_clip_limit: float = 2.6
    clahe_grid_size: int = 8

    # YOLO Model
    yolo_model_path: str = "models/yolov8n.pt"
    yolo_device: Literal["cpu", "cuda", "mps"] = "cpu"
    yolo_half_precision: bool = False

    # Tracking & Second-Stage Validation (Elevated Surveillance Camera Defaults)
    tracker_type: Literal["bytetrack", "botsort", "lightweight"] = "bytetrack"
    track_buffer: int = 30
    track_thresh: float = 0.06
    match_threshold: float = 0.20
    min_box_area: int = 10
    max_box_area: float = 250000.0
    min_hits: int = 1
    track_validation_enabled: bool = True
    max_aspect_ratio: float = 2.8
    min_aspect_ratio: float = 0.12
    max_velocity_jump: float = 150.0
    min_track_confidence: float = 0.06

    # Re-ID (Fast Appearance Vectorized / Optional Model)
    reid_enabled: bool = False
    reid_model_path: str = "models/osnet_x1_0.pth"
    reid_threshold: float = 0.65
    reid_ttl_frames: int = 90
    reid_max_gallery_size: int = 200

    # Analytics
    density_grid_size: float = 1.0
    occupancy_warning_threshold: float = 0.7
    occupancy_critical_threshold: float = 0.9
    flow_window_seconds: int = 60
    bottleneck_persistence_frames: int = 30

    # Risk Engine
    risk_density_weight: float = 0.3
    risk_occupancy_weight: float = 0.2
    risk_movement_weight: float = 0.2
    risk_flow_weight: float = 0.15
    risk_bottleneck_weight: float = 0.15
    risk_safe_threshold: float = 30.0
    risk_warning_threshold: float = 60.0
    risk_critical_threshold: float = 80.0
    risk_temporal_smoothing: float = 0.3

    # Alerts
    alert_cooldown_seconds: int = 30
    alert_max_active: int = 100
    alert_sound_enabled: bool = True

    # Surveillance Camera Perspective & Stream Defaults (Elevated / Angled)
    camera_mount_height_m: float = 12.0
    camera_tilt_deg: float = -35.0
    surveillance_mock_mode: bool = True
    surveillance_rtsp_url: Optional[str] = None
    surveillance_telemetry_port: int = 14550
    # Backward-compatible stream configuration aliases
    drone_mock_mode: bool = True
    drone_rtsp_url: Optional[str] = None
    drone_telemetry_port: int = 14550

    # Mapping
    default_map_center_lat: float = 0.0
    default_map_center_lon: float = 0.0
    default_map_zoom: int = 18

    @property
    def base_dir(self) -> Path:
        # Base dir is the sentinel root directory
        curr = Path(__file__).resolve()
        if curr.parent.name == "sentinel":
            return curr.parent
        elif (curr.parent / "sentinel").exists():
            return curr.parent / "sentinel"
        return curr.parent

    @property
    def models_dir(self) -> Path:
        return self.base_dir / "data" / "models"

    @property
    def sample_videos_dir(self) -> Path:
        return self.base_dir / "data" / "sample_videos"

    @property
    def resolved_yolo_model_path(self) -> Path:
        path = Path(self.yolo_model_path)
        if not path.is_absolute():
            # Prioritize fine-tuned DroneCrowd weights when using default YOLO model
            if path.name in ("yolov8n.pt", "yolov8.pt", "yolo.pt", "yolov8n_dronecrowd.pt"):
                dc_candidate = self.models_dir / "yolov8n_dronecrowd.pt"
                if dc_candidate.exists():
                    return dc_candidate
            candidate = self.models_dir / path.name
            if candidate.exists():
                return candidate
            if (self.base_dir / path.name).exists():
                return self.base_dir / path.name
            return candidate
        return path

    @property
    def resolved_reid_model_path(self) -> Path:
        path = Path(self.reid_model_path)
        if not path.is_absolute():
            return self.models_dir / path.name
        return path


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

__all__ = ["Settings", "get_settings", "settings"]
