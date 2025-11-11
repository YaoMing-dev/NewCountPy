"""
Enhanced Detection Engine with Multi-Model Support
Optimized for detecting chairs in various lighting conditions and colors
"""
import os
import sys
from typing import List, Dict, Tuple
import cv2
import numpy as np
from ultralytics import YOLO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import get_project_root


class EnhancedDetectionEngine:
    """
    Enhanced detection engine with:
    - Multiple model support (yolov8n, yolov8s, yolov8m)
    - Image preprocessing for dark chairs
    - Multi-threshold detection
    - Ensemble predictions
    """

    def __init__(self, model_name='yolov8s.pt', confidence_threshold=0.5):
        """
        Initialize enhanced YOLO detection engine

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

        # Preprocessing settings
        self.enable_preprocessing = True
        self.use_ensemble = False

    def _load_model(self):
        """Load YOLO model"""
        try:
            models_dir = os.path.join(get_project_root(), 'models')
            model_path = os.path.join(models_dir, self.model_name)

            if os.path.exists(model_path):
                print(f"Loading model from: {model_path}")
                self.model = YOLO(model_path)
            else:
                print(f"Downloading model: {self.model_name}")
                self.model = YOLO(self.model_name)
                os.makedirs(models_dir, exist_ok=True)

            print(f"Model loaded successfully: {self.model_name}")

        except Exception as e:
            print(f"Error loading model: {e}")
            raise

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image to enhance detection of dark/black chairs

        Args:
            image: input image (BGR)

        Returns:
            preprocessed image
        """
        if not self.enable_preprocessing:
            return image

        # Convert to LAB color space for better contrast
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)

        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l_clahe = clahe.apply(l)

        # Merge channels
        lab_clahe = cv2.merge([l_clahe, a, b])

        # Convert back to BGR
        enhanced = cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2BGR)

        # Slight sharpening for chair edges
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        sharpened = cv2.filter2D(enhanced, -1, kernel)

        # Blend original and sharpened (70% enhanced, 30% original)
        result = cv2.addWeighted(enhanced, 0.7, sharpened, 0.3, 0)

        return result

    def detect_with_preprocessing(self, image: np.ndarray, conf_threshold: float) -> List[Dict]:
        """
        Detect with preprocessing

        Args:
            image: input image
            conf_threshold: confidence threshold

        Returns:
            list of detections
        """
        # Preprocess image
        preprocessed = self.preprocess_image(image)

        # Run inference on preprocessed image
        results = self.model(preprocessed, conf=conf_threshold, verbose=False)

        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                class_name = result.names[class_id]

                if class_name not in self.target_classes:
                    continue

                confidence = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                detections.append({
                    'class': class_name,
                    'confidence': confidence,
                    'bbox': [int(x1), int(y1), int(x2), int(y2)]
                })

        return detections

    def detect_multi_threshold(self, image: np.ndarray) -> Tuple[List[Dict], int, int]:
        """
        Detect using multiple thresholds and merge results
        Strategy: Use lower threshold for chairs, normal threshold for persons

        Args:
            image: input image

        Returns:
            (detections, person_count, chair_count)
        """
        # Threshold for persons (higher - more accurate)
        person_threshold = max(self.confidence_threshold, 0.45)

        # Threshold for chairs (lower - detect more)
        chair_threshold = max(self.confidence_threshold * 0.6, 0.25)

        all_detections = []

        # Detect persons with higher threshold
        person_detections = self._detect_class(image, 'person', person_threshold)
        all_detections.extend(person_detections)

        # Detect chairs with lower threshold on preprocessed image
        chair_detections = self.detect_with_preprocessing(image, chair_threshold)
        chair_detections = [d for d in chair_detections if d['class'] == 'chair']

        # Remove duplicate chairs using NMS-like approach
        chair_detections = self._remove_duplicates(chair_detections)
        all_detections.extend(chair_detections)

        # Count
        person_count = sum(1 for d in all_detections if d['class'] == 'person')
        chair_count = sum(1 for d in all_detections if d['class'] == 'chair')

        return all_detections, person_count, chair_count

    def _detect_class(self, image: np.ndarray, class_name: str, threshold: float) -> List[Dict]:
        """Detect specific class with threshold"""
        results = self.model(image, conf=threshold, verbose=False)

        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                cls_name = result.names[cls_id]

                if cls_name != class_name:
                    continue

                confidence = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                detections.append({
                    'class': cls_name,
                    'confidence': confidence,
                    'bbox': [int(x1), int(y1), int(x2), int(y2)]
                })

        return detections

    def _remove_duplicates(self, detections: List[Dict], iou_threshold: float = 0.5) -> List[Dict]:
        """
        Remove duplicate detections using Non-Maximum Suppression

        Args:
            detections: list of detections
            iou_threshold: IoU threshold for considering duplicates

        Returns:
            filtered detections
        """
        if not detections:
            return []

        # Sort by confidence (descending)
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)

        filtered = []
        while detections:
            # Take highest confidence detection
            best = detections.pop(0)
            filtered.append(best)

            # Remove overlapping detections
            detections = [d for d in detections if self._calculate_iou(best['bbox'], d['bbox']) < iou_threshold]

        return filtered

    def _calculate_iou(self, box1: List[int], box2: List[int]) -> float:
        """Calculate Intersection over Union"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2

        # Intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        intersection = (x2_i - x1_i) * (y2_i - y1_i)

        # Union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))

    def detect(self, image: np.ndarray) -> Tuple[List[Dict], int, int]:
        """
        Perform detection on image using enhanced multi-threshold approach

        Args:
            image: numpy array (OpenCV BGR format)

        Returns:
            tuple of (detections, person_count, chair_count)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        # Use multi-threshold detection for better results
        return self.detect_multi_threshold(image)

    def detect_from_file(self, image_path: str) -> Tuple[np.ndarray, List[Dict], int, int]:
        """
        Perform detection on image file

        Args:
            image_path: path to image file

        Returns:
            tuple of (image, detections, person_count, chair_count)
        """
        image = cv2.imread(image_path)

        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")

        detections, person_count, chair_count = self.detect(image)

        return image, detections, person_count, chair_count

    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'model_name': self.model_name,
            'confidence_threshold': self.confidence_threshold,
            'target_classes': self.target_classes,
            'preprocessing_enabled': self.enable_preprocessing,
            'ensemble_enabled': self.use_ensemble
        }


def create_enhanced_detector(confidence_threshold=0.5, model_size='medium'):
    """
    Create an enhanced detection engine with optimized settings

    Args:
        confidence_threshold: confidence threshold
        model_size: 'small', 'medium', or 'large'

    Returns:
        EnhancedDetectionEngine instance
    """
    model_map = {
        'nano': 'yolov8n.pt',
        'small': 'yolov8s.pt',
        'medium': 'yolov8m.pt',
        'large': 'yolov8l.pt'
    }

    model_name = model_map.get(model_size, 'yolov8s.pt')

    return EnhancedDetectionEngine(model_name=model_name, confidence_threshold=confidence_threshold)
