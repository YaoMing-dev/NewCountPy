"""
Ultra-Enhanced Detection Engine - The Ultimate Solution
Features:
- Ensemble of YOLOv8x + YOLOv11m (best models)
- Ultra-low threshold (0.15) for chairs
- Test Time Augmentation (TTA)
- Advanced preprocessing
- Multi-scale detection
- Voting mechanism
"""
import os
import sys
from typing import List, Dict, Tuple, Optional
import cv2
import numpy as np
from ultralytics import YOLO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import get_project_root


class UltraDetectionEngine:
    """
    Ultimate detection engine with ensemble + TTA + advanced preprocessing
    Designed to detect ALL chairs including dark/occluded ones
    """

    def __init__(self, confidence_threshold=0.5):
        """
        Initialize Ultra Detection Engine

        Args:
            confidence_threshold: base confidence threshold (will be adjusted per class)
        """
        self.confidence_threshold = confidence_threshold
        self.models = []
        self.target_classes = ['person', 'chair']

        # Load multiple models for ensemble
        self._load_models()

        # Detection settings
        self.person_threshold = max(confidence_threshold, 0.45)
        self.chair_threshold = 0.12  # Even lower for chairs
        self.enable_tta = True
        self.enable_preprocessing = True
        self.enable_ensemble = True
        self.enable_tiled_detection = True  # NEW: Tiled detection for dense objects

    def _load_models(self):
        """Load multiple YOLO models for ensemble"""
        models_dir = os.path.join(get_project_root(), 'models')
        os.makedirs(models_dir, exist_ok=True)

        # Priority: YOLOv8x (best accuracy) > YOLOv8l > YOLOv8m
        model_candidates = ['yolov8x.pt', 'yolov8l.pt', 'yolov8m.pt']

        print("Loading models for ensemble detection...")

        for model_name in model_candidates:
            try:
                model_path = os.path.join(models_dir, model_name)

                if os.path.exists(model_path):
                    print(f"  ✓ Loading {model_name} from cache...")
                    model = YOLO(model_path)
                else:
                    print(f"  ⬇ Downloading {model_name}...")
                    model = YOLO(model_name)

                self.models.append({
                    'name': model_name,
                    'model': model,
                    'weight': self._get_model_weight(model_name)
                })
                print(f"  ✓ {model_name} loaded (weight: {self._get_model_weight(model_name)})")

                # Load at least 1 model, preferably 2
                if len(self.models) >= 2:
                    break

            except Exception as e:
                print(f"  ✗ Failed to load {model_name}: {e}")
                continue

        if not self.models:
            # Fallback to YOLOv8s
            print("  ⚠ Loading fallback model (YOLOv8s)...")
            self.models.append({
                'name': 'yolov8s.pt',
                'model': YOLO('yolov8s.pt'),
                'weight': 1.0
            })

        print(f"✓ Loaded {len(self.models)} model(s) for ensemble")

    def _get_model_weight(self, model_name: str) -> float:
        """Get voting weight for each model"""
        weights = {
            'yolov8x.pt': 1.0,   # Highest accuracy
            'yolov8l.pt': 0.9,
            'yolov8m.pt': 0.8,
            'yolov8s.pt': 0.7,
            'yolov8n.pt': 0.6
        }
        return weights.get(model_name, 0.5)

    def preprocess_advanced(self, image: np.ndarray) -> np.ndarray:
        """
        Advanced preprocessing for dark/occluded chairs

        Args:
            image: input BGR image

        Returns:
            enhanced image
        """
        if not self.enable_preprocessing:
            return image

        # Convert to LAB
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)

        # Aggressive CLAHE for L channel
        clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))
        l_enhanced = clahe.apply(l)

        # Enhance shadows (boost dark areas)
        l_enhanced = cv2.addWeighted(l_enhanced, 1.2, l, -0.2, 10)
        l_enhanced = np.clip(l_enhanced, 0, 255).astype(np.uint8)

        # Merge and convert back
        lab_enhanced = cv2.merge([l_enhanced, a, b])
        bgr_enhanced = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)

        # Bilateral filter to preserve edges while smoothing
        bilateral = cv2.bilateralFilter(bgr_enhanced, 9, 75, 75)

        # Sharpen
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        sharpened = cv2.filter2D(bilateral, -1, kernel)

        # Blend: 60% enhanced + 40% original
        result = cv2.addWeighted(sharpened, 0.6, image, 0.4, 0)

        return result

    def detect_with_tta(self, image: np.ndarray, model_info: Dict) -> List[Dict]:
        """
        Test Time Augmentation - detect on multiple image variants

        Args:
            image: input image
            model_info: model dictionary

        Returns:
            aggregated detections
        """
        model = model_info['model']
        all_detections = []

        # Original
        detections = self._detect_single(image, model, 'original')
        all_detections.extend(detections)

        if not self.enable_tta:
            return all_detections

        # Horizontal flip
        flipped = cv2.flip(image, 1)
        detections_flip = self._detect_single(flipped, model, 'flipped')
        # Unflip bboxes
        h, w = image.shape[:2]
        for det in detections_flip:
            x1, y1, x2, y2 = det['bbox']
            det['bbox'] = [w - x2, y1, w - x1, y2]
        all_detections.extend(detections_flip)

        # Brightness adjustment (+20%)
        bright = cv2.convertScaleAbs(image, alpha=1.2, beta=20)
        detections_bright = self._detect_single(bright, model, 'bright')
        all_detections.extend(detections_bright)

        # Darkness adjustment (-15%)
        dark = cv2.convertScaleAbs(image, alpha=0.85, beta=-15)
        detections_dark = self._detect_single(dark, model, 'dark')
        all_detections.extend(detections_dark)

        return all_detections

    def _detect_single(self, image: np.ndarray, model: YOLO,
                      variant: str = 'original') -> List[Dict]:
        """
        Detect on single image variant with tiled strategy for dense objects

        Args:
            image: input image
            model: YOLO model
            variant: image variant name

        Returns:
            detections
        """
        detections = []
        
        # Full image detection (lower NMS for more detections)
        results = model(image, conf=0.08, iou=0.3, verbose=False)
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                class_name = result.names[class_id]

                if class_name not in self.target_classes:
                    continue

                confidence = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                # Apply class-specific threshold
                if class_name == 'person' and confidence < self.person_threshold:
                    continue
                if class_name == 'chair' and confidence < self.chair_threshold:
                    continue

                detections.append({
                    'class': class_name,
                    'confidence': confidence,
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'variant': variant
                })
        
        # Tiled detection for chairs (only on original, not TTA variants)
        if self.enable_tiled_detection and variant == 'original':
            tiled_chairs = self._detect_tiled(image, model)
            detections.extend(tiled_chairs)

        return detections
    
    def _detect_tiled(self, image: np.ndarray, model: YOLO) -> List[Dict]:
        """
        Detect using sliding window tiles for dense chair detection
        
        Args:
            image: input image
            model: YOLO model
            
        Returns:
            chair detections from tiles
        """
        h, w = image.shape[:2]
        detections = []
        
        # Tile parameters - overlap to avoid missing objects at edges
        tile_size = 640  # YOLO optimal size
        overlap = 0.25
        stride = int(tile_size * (1 - overlap))
        
        tiles_processed = 0
        
        for y in range(0, h, stride):
            for x in range(0, w, stride):
                # Extract tile with bounds check
                x2 = min(x + tile_size, w)
                y2 = min(y + tile_size, h)
                x1 = max(0, x2 - tile_size)
                y1 = max(0, y2 - tile_size)
                
                tile = image[y1:y2, x1:x2]
                
                # Skip if tile too small
                if tile.shape[0] < 320 or tile.shape[1] < 320:
                    continue
                
                # Detect on tile with very low NMS
                results = model(tile, conf=0.08, iou=0.25, verbose=False)
                tiles_processed += 1
                
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        class_id = int(box.cls[0])
                        class_name = result.names[class_id]
                        
                        # Only chairs from tiles
                        if class_name != 'chair':
                            continue
                        
                        confidence = float(box.conf[0])
                        if confidence < self.chair_threshold:
                            continue
                        
                        # Convert tile coordinates to full image coordinates
                        tx1, ty1, tx2, ty2 = box.xyxy[0].cpu().numpy()
                        
                        detections.append({
                            'class': 'chair',
                            'confidence': confidence * 0.95,  # Slight penalty for tile detection
                            'bbox': [int(x1 + tx1), int(y1 + ty1), 
                                   int(x1 + tx2), int(y1 + ty2)],
                            'variant': 'tiled'
                        })
        
        return detections

    def ensemble_detect(self, image: np.ndarray) -> Tuple[List[Dict], int, int]:
        """
        Ensemble detection using multiple models + TTA

        Args:
            image: input BGR image

        Returns:
            (detections, person_count, chair_count)
        """
        # Preprocess image
        enhanced_image = self.preprocess_advanced(image)

        all_detections = []

        # Run each model with TTA
        for model_info in self.models:
            print(f"  Running {model_info['name']}...")

            # Detect on enhanced image
            detections = self.detect_with_tta(enhanced_image, model_info)

            # Apply model weight to confidence
            weight = model_info['weight']
            for det in detections:
                det['confidence'] = det['confidence'] * weight
                det['model'] = model_info['name']

            all_detections.extend(detections)

        print(f"  Total raw detections: {len(all_detections)}")

        # Aggregate detections using weighted voting
        aggregated = self._aggregate_detections(all_detections)

        print(f"  After aggregation: {len(aggregated)}")

        # Count
        person_count = sum(1 for d in aggregated if d['class'] == 'person')
        chair_count = sum(1 for d in aggregated if d['class'] == 'chair')

        return aggregated, person_count, chair_count

    def _aggregate_detections(self, detections: List[Dict],
                             iou_threshold: float = 0.35) -> List[Dict]:
        """
        Aggregate detections from multiple models/variants using weighted voting

        Args:
            detections: all detections from ensemble
            iou_threshold: IoU threshold for grouping (lower = less merging)

        Returns:
            aggregated detections
        """
        if not detections:
            return []

        # Group by class with different IoU for each
        persons = [d for d in detections if d['class'] == 'person']
        chairs = [d for d in detections if d['class'] == 'chair']

        aggregated = []
        aggregated.extend(self._aggregate_class(persons, 0.40))  # Person: normal IoU
        aggregated.extend(self._aggregate_class(chairs, 0.30))   # Chair: lower IoU (less aggressive merge)

        return aggregated

    def _aggregate_class(self, detections: List[Dict],
                        iou_threshold: float) -> List[Dict]:
        """
        Aggregate detections of same class

        Args:
            detections: detections of single class
            iou_threshold: IoU threshold

        Returns:
            aggregated detections
        """
        if not detections:
            return []

        # Sort by confidence
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)

        aggregated = []
        used = set()

        for i, det1 in enumerate(detections):
            if i in used:
                continue

            # Find all overlapping detections
            cluster = [det1]
            cluster_indices = [i]

            for j, det2 in enumerate(detections[i+1:], start=i+1):
                if j in used:
                    continue

                iou = self._calculate_iou(det1['bbox'], det2['bbox'])
                if iou >= iou_threshold:
                    cluster.append(det2)
                    cluster_indices.append(j)

            # Mark as used
            used.update(cluster_indices)

            # Weighted average of bboxes
            total_weight = sum(d['confidence'] for d in cluster)

            avg_bbox = [0, 0, 0, 0]
            for d in cluster:
                weight = d['confidence'] / total_weight
                for k in range(4):
                    avg_bbox[k] += d['bbox'][k] * weight

            avg_bbox = [int(x) for x in avg_bbox]

            # Aggregated detection
            aggregated.append({
                'class': det1['class'],
                'confidence': max(d['confidence'] for d in cluster),
                'bbox': avg_bbox,
                'vote_count': len(cluster)
            })

        return aggregated

    def _calculate_iou(self, box1: List[int], box2: List[int]) -> float:
        """Calculate Intersection over Union"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2

        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    def detect(self, image: np.ndarray) -> Tuple[List[Dict], int, int]:
        """
        Perform ultra-enhanced detection

        Args:
            image: numpy array (OpenCV BGR format)

        Returns:
            tuple of (detections, person_count, chair_count)
        """
        if not self.models:
            raise RuntimeError("No models loaded")

        print("Running ultra-enhanced detection...")
        return self.ensemble_detect(image)

    def detect_from_file(self, image_path: str) -> Tuple[np.ndarray, List[Dict], int, int]:
        """Detect from image file"""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")

        detections, person_count, chair_count = self.detect(image)
        return image, detections, person_count, chair_count

    def set_confidence_threshold(self, threshold: float):
        """Set base confidence threshold"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        self.person_threshold = max(threshold, 0.45)
        # Chair threshold stays ultra-low
        self.chair_threshold = 0.12

    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'models': [m['name'] for m in self.models],
            'confidence_threshold': self.confidence_threshold,
            'person_threshold': self.person_threshold,
            'chair_threshold': self.chair_threshold,
            'tta_enabled': self.enable_tta,
            'preprocessing_enabled': self.enable_preprocessing,
            'ensemble_enabled': self.enable_ensemble,
            'tiled_detection_enabled': self.enable_tiled_detection
        }


def create_ultra_detector(confidence_threshold=0.5):
    """
    Create ultra-enhanced detector

    Args:
        confidence_threshold: base confidence threshold

    Returns:
        UltraDetectionEngine instance
    """
    return UltraDetectionEngine(confidence_threshold=confidence_threshold)
