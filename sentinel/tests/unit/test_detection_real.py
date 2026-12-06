"""
Unit tests for YOLO Person Detection with real weights (Phase 2)
"""

import pytest
import numpy as np
import cv2
from pathlib import Path
import time

from app.detection.yolo_detector import YOLODetector
from app.detection.models import DetectorConfig, DetectionResult
from app.detection.detector import DetectionContext, ModelLoadError


class TestYOLODetectionRealWeights:
    """Tests verifying real YOLO model weights, device selection, and detection inference."""

    @pytest.fixture
    def detector(self):
        config = DetectorConfig(
            model_path="data/models/yolov8n.pt",
            confidence_threshold=0.3,
            iou_threshold=0.45,
            enable_dense_slicing=False,
            device="cpu",
            classes=[0],  # Person class only
        )
        det = YOLODetector(config)
        det.load_model()
        return det

    def test_model_loading_and_metadata(self, detector):
        assert detector.is_loaded is True
        info = detector.model_info
        assert info is not None
        assert info.name == "yolov8n"
        assert info.device == "cpu"
        assert 0 in info.class_names
        assert info.class_names[0] == "person"

    def test_missing_model_handling(self):
        bad_config = DetectorConfig(model_path="models/non_existent_weights_xyz.pt")
        bad_detector = YOLODetector(bad_config)
        # Should return False gracefully and not crash
        assert bad_detector.load_model() is False
        assert bad_detector.is_loaded is False

    def test_detection_on_empty_frame(self, detector):
        frame = np.full((480, 640, 3), 128, dtype=np.uint8)
        ctx = DetectionContext(frame_number=1, timestamp=0.0, original_frame_shape=(480, 640))
        result = detector.detect(frame, ctx)

        assert isinstance(result, DetectionResult)
        assert result.frame_number == 1
        assert result.image_width == 640
        assert result.image_height == 480
        assert result.processing_time_ms >= 0
        assert len(result.detections) == 0

    def test_person_class_filtering_and_confidence(self, detector):
        # Create an image with drawing that simulates a person
        frame = np.full((480, 640, 3), 200, dtype=np.uint8)
        # Draw a synthetic humanoid figure
        cv2.circle(frame, (320, 180), 30, (30, 30, 30), -1)  # head
        cv2.rectangle(frame, (280, 210), (360, 340), (40, 40, 180), -1)  # body
        cv2.rectangle(frame, (290, 340), (320, 440), (20, 20, 20), -1)  # left leg
        cv2.rectangle(frame, (330, 340), (360, 440), (20, 20, 20), -1)  # right leg

        ctx = DetectionContext(frame_number=2, timestamp=0.066, original_frame_shape=(480, 640))
        result = detector.detect(frame, ctx)

        # For any detected objects, they must strictly be the person class (0)
        for det in result.detections:
            assert det.class_id == 0
            assert det.class_name == "person"
            assert det.confidence >= 0.3

    def test_detection_performance_measurement(self, detector):
        frame = np.full((480, 640, 3), 100, dtype=np.uint8)
        ctx = DetectionContext(frame_number=3, timestamp=0.1, original_frame_shape=(480, 640))
        t0 = time.perf_counter()
        result = detector.detect(frame, ctx)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        assert result.processing_time_ms > 0
        assert result.processing_time_ms <= elapsed_ms + 10  # within margin

    def test_detect_without_context_argument(self, detector):
        """Verify detector.detect(frame) works smoothly without context positional argument."""
        frame = np.full((480, 640, 3), 128, dtype=np.uint8)
        result = detector.detect(frame)
        assert isinstance(result, DetectionResult)
        assert result.frame_number == 0
        assert result.image_width == 640
        assert result.image_height == 480
        assert result.processing_time_ms >= 0

    def test_adaptive_aerial_slicing(self):
        """Verify adaptive aerial sliced inference engages when enabled."""
        config = DetectorConfig(
            model_path="data/models/yolov8n.pt",
            confidence_threshold=0.5,
            enable_aerial_slicing=True,
            aerial_confidence=0.08,
            aerial_iou_threshold=0.60,
            aerial_tile_rows=4,
            aerial_tile_cols=6,
            device="cpu",
            classes=[0],
        )
        detector = YOLODetector(config)
        assert detector.load_model() is True

        # Draw a synthetic humanoid figure that full-frame YOLO misses at conf=0.5
        frame = np.full((480, 640, 3), 200, dtype=np.uint8)
        cv2.circle(frame, (320, 180), 30, (30, 30, 30), -1)
        cv2.rectangle(frame, (280, 210), (360, 340), (40, 40, 180), -1)
        cv2.rectangle(frame, (290, 340), (320, 440), (20, 20, 20), -1)
        cv2.rectangle(frame, (330, 340), (360, 440), (20, 20, 20), -1)

        ctx = DetectionContext(frame_number=10, timestamp=0.33, original_frame_shape=(480, 640))
        result = detector.detect(frame, ctx)

        assert isinstance(result, DetectionResult)
        assert result.is_aerial_slicing is True
        assert result.raw_box_count > 0
        assert result.post_nms_count > 0
        assert len(result.detections) == result.post_nms_count
        assert all(d.class_id == 0 for d in result.detections)

    def test_elevated_surveillance_dense_crowd_merging(self):
        """Verify dense-crowd slicing engages even when full-frame YOLO finds >0 foreground people."""
        det = YOLODetector()  # Uses default elevated surveillance config
        assert det.load_model() is True
        assert det.config.confidence_threshold == 0.25
        assert det.config.iou_threshold == 0.55

        demo_video = Path("sentinel/data/sample_videos/demo_drone_crowd.mp4")
        if not demo_video.exists():
            demo_video = Path("data/sample_videos/demo_drone_crowd.mp4")
        if demo_video.exists():
            cap = cv2.VideoCapture(str(demo_video))
            ret, frame = cap.read()
            cap.release()
            assert ret and frame is not None
            res = det.detect(frame, DetectionContext(frame_number=1, original_frame_shape=frame.shape[:2]))
            assert res.is_dense_slicing is True
            assert res.person_count >= 10
            assert res.post_nms_count == len(res.detections)

        dense_img = Path("sentinel/data/sample_videos/uploads/frame_523.jpg")
        if dense_img.exists():
            img = cv2.imread(str(dense_img))
            h, w = img.shape[:2]
            scaled = cv2.resize(img, (640, int(round(h * 640 / w))), interpolation=cv2.INTER_AREA)
            res_dense = det.detect(scaled, DetectionContext(frame_number=1, original_frame_shape=scaled.shape[:2]))
            assert res_dense.is_dense_slicing is True
            assert res_dense.person_count >= 100




