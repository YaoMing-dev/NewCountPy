"""
Detection Engine using YOLOv8 for person and chair detection
"""
import os
import sys
from typing import List, Dict, Tuple
import cv2
import numpy as np
from ultralytics import YOLO

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import get_project_root


class DetectionEngine:
    def __init__(self, model_name='yolov8n.pt', confidence_threshold=0.5):
        """
        Initialize YOLO detection engine

        Args:
            model_name: YOLO model to use (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
            confidence_threshold: minimum confidence threshold for detections
        """
        self.confidence_threshold = confidence_threshold
        self.model_name = model_name
        self.model = None
        self._load_model()

        # COCO class names we're interested in
        self.target_classes = ['person', 'chair']

    def _load_model(self):
        """Load YOLO model"""
        try:
            # Check if model exists in models directory
            models_dir = os.path.join(get_project_root(), 'models')
            model_path = os.path.join(models_dir, self.model_name)

            if os.path.exists(model_path):
                print(f"Loading model from: {model_path}")
                self.model = YOLO(model_path)
            else:
                print(f"Downloading model: {self.model_name}")
                self.model = YOLO(self.model_name)
                # Save model to models directory
                os.makedirs(models_dir, exist_ok=True)
                # The model will be cached automatically by ultralytics

            print(f"Model loaded successfully: {self.model_name}")

        except Exception as e:
            print(f"Error loading model: {e}")
            raise

    def set_confidence_threshold(self, threshold: float):
        """
        Set confidence threshold

        Args:
            threshold: confidence threshold (0.0 to 1.0)
        """
        self.confidence_threshold = max(0.0, min(1.0, threshold))

    def detect(self, image: np.ndarray) -> Tuple[List[Dict], int, int]:
        """
        Perform detection on image

        Args:
            image: numpy array (OpenCV BGR format)

        Returns:
            tuple of (detections, person_count, chair_count)
            detections: list of detection dictionaries
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        # Run inference
        results = self.model(image, conf=self.confidence_threshold, verbose=False)

        detections = []
        person_count = 0
        chair_count = 0

        # Process results
        for result in results:
            boxes = result.boxes

            for box in boxes:
                # Get class name
                class_id = int(box.cls[0])
                class_name = result.names[class_id]

                # Only process person and chair
                if class_name not in self.target_classes:
                    continue

                # Get confidence
                confidence = float(box.conf[0])

                # Get bounding box
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                detection = {
                    'class': class_name,
                    'confidence': confidence,
                    'bbox': [int(x1), int(y1), int(x2), int(y2)]
                }

                detections.append(detection)

                # Count
                if class_name == 'person':
                    person_count += 1
                elif class_name == 'chair':
                    chair_count += 1

        return detections, person_count, chair_count

    def detect_from_file(self, image_path: str) -> Tuple[np.ndarray, List[Dict], int, int]:
        """
        Perform detection on image file

        Args:
            image_path: path to image file

        Returns:
            tuple of (image, detections, person_count, chair_count)
        """
        # Read image
        image = cv2.imread(image_path)

        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")

        # Perform detection
        detections, person_count, chair_count = self.detect(image)

        return image, detections, person_count, chair_count

    def detect_batch(self, image_paths: List[str], callback=None) -> List[Dict]:
        """
        Perform detection on multiple images

        Args:
            image_paths: list of image paths
            callback: optional callback function(current, total) for progress

        Returns:
            list of results, each containing:
            {
                'path': image path,
                'detections': list of detections,
                'person_count': int,
                'chair_count': int,
                'success': bool,
                'error': error message if failed
            }
        """
        results = []
        total = len(image_paths)

        for idx, image_path in enumerate(image_paths):
            try:
                image, detections, person_count, chair_count = self.detect_from_file(image_path)

                results.append({
                    'path': image_path,
                    'detections': detections,
                    'person_count': person_count,
                    'chair_count': chair_count,
                    'success': True,
                    'error': None
                })

            except Exception as e:
                results.append({
                    'path': image_path,
                    'detections': [],
                    'person_count': 0,
                    'chair_count': 0,
                    'success': False,
                    'error': str(e)
                })

            # Call progress callback
            if callback:
                callback(idx + 1, total)

        return results

    def get_model_info(self) -> Dict:
        """
        Get model information

        Returns:
            dictionary with model info
        """
        return {
            'model_name': self.model_name,
            'confidence_threshold': self.confidence_threshold,
            'target_classes': self.target_classes
        }


# Convenience function to create a default detection engine
def create_detector(confidence_threshold=0.5):
    """
    Create a detection engine with default settings

    Args:
        confidence_threshold: confidence threshold

    Returns:
        DetectionEngine instance
    """
    return DetectionEngine(model_name='yolov8n.pt', confidence_threshold=confidence_threshold)
