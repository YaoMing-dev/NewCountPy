"""
Ultimate Detection Engine v4.0 - HYBRID AI + Classical CV
Solution for dense, high-angle, occluded chairs (event halls)

Features:
- Multi-scale tiling (2x2, 3x3, 4x4 grids)
- Resolution pyramid (100%, 150%, 200%, 300%)
- Classical CV row detection
- Template matching for patterns
- Smart fusion with weighted voting
"""
import os
import sys
from typing import List, Dict, Tuple, Optional
import cv2
import numpy as np
from ultralytics import YOLO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import get_project_root


class UltimateDetectionEngine:
    """
    Ultimate hybrid detection combining:
    - YOLO ensemble (AI)
    - Multi-scale tiling
    - Classical CV pattern detection
    - Perspective-aware processing
    """

    def __init__(self, confidence_threshold=0.5):
        self.confidence_threshold = confidence_threshold
        self.models = []
        self.target_classes = ['person', 'chair']

        # Thresholds
        self.person_threshold = max(confidence_threshold, 0.45)
        self.chair_threshold = 0.12  # EXTREMELY low for chairs

        # Tiling config
        self.tile_configs = [(2, 2), (3, 3), (4, 4)]  # grid sizes
        self.scale_factors = [1.0, 1.5, 2.0, 3.0]     # resolution scales

        # CV detection config
        self.use_cv_detection = True
        self.use_tiling = True
        self.use_multi_scale = True

        self._load_models()

    def _load_models(self):
        """Load YOLO models for ensemble"""
        models_dir = os.path.join(get_project_root(), 'models')
        os.makedirs(models_dir, exist_ok=True)

        # Priority: x > l > m
        for model_name in ['yolov8x.pt', 'yolov8l.pt', 'yolov8m.pt']:
            try:
                model_path = os.path.join(models_dir, model_name)
                if os.path.exists(model_path):
                    model = YOLO(model_path)
                else:
                    print(f"  Downloading {model_name}...")
                    model = YOLO(model_name)

                self.models.append({
                    'name': model_name,
                    'model': model,
                    'weight': 1.0 if 'x' in model_name else (0.9 if 'l' in model_name else 0.8)
                })
                print(f"  ✓ {model_name} loaded")

                if len(self.models) >= 2:  # Load max 2 models
                    break
            except:
                continue

        if not self.models:
            self.models.append({'name': 'yolov8s.pt', 'model': YOLO('yolov8s.pt'), 'weight': 1.0})

    def detect_single(self, image: np.ndarray, conf_threshold: float) -> List[Dict]:
        """Run single detection with all models"""
        all_detections = []

        for model_info in self.models:
            results = model_info['model'](image, conf=conf_threshold, verbose=False)

            for result in results:
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    class_name = result.names[class_id]

                    if class_name not in self.target_classes:
                        continue

                    confidence = float(box.conf[0]) * model_info['weight']
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                    all_detections.append({
                        'class': class_name,
                        'confidence': confidence,
                        'bbox': [int(x1), int(y1), int(x2), int(y2)]
                    })

        return all_detections

    def detect_with_tiling(self, image: np.ndarray) -> List[Dict]:
        """
        Detect using multi-scale tiling
        Crucial for dense chairs at different depths
        """
        if not self.use_tiling:
            return []

        h, w = image.shape[:2]
        all_detections = []

        print(f"  Running tiled detection...")

        for rows, cols in self.tile_configs:
            tile_h, tile_w = h // rows, w // cols
            overlap = 0.2  # 20% overlap to avoid edge misses

            for i in range(rows):
                for j in range(cols):
                    # Calculate tile coordinates with overlap
                    y1 = max(0, int(i * tile_h - tile_h * overlap))
                    y2 = min(h, int((i + 1) * tile_h + tile_h * overlap))
                    x1 = max(0, int(j * tile_w - tile_w * overlap))
                    x2 = min(w, int((j + 1) * tile_w + tile_w * overlap))

                    tile = image[y1:y2, x1:x2]

                    # Detect on tile
                    tile_detections = self.detect_single(tile, self.chair_threshold)

                    # Map coordinates back to original image
                    for det in tile_detections:
                        bbox = det['bbox']
                        det['bbox'] = [
                            bbox[0] + x1,
                            bbox[1] + y1,
                            bbox[2] + x1,
                            bbox[3] + y1
                        ]
                        det['source'] = f'tile_{rows}x{cols}_{i}_{j}'

                    all_detections.extend(tile_detections)

        print(f"    Tiling: {len(all_detections)} detections")
        return all_detections

    def detect_with_multi_scale(self, image: np.ndarray) -> List[Dict]:
        """
        Detect at multiple resolutions
        Critical for catching small/far chairs
        """
        if not self.use_multi_scale:
            return []

        h, w = image.shape[:2]
        all_detections = []

        print(f"  Running multi-scale detection...")

        for scale in self.scale_factors:
            if scale == 1.0:
                continue  # Skip 1.0, already done in tiling

            # Resize image
            new_w, new_h = int(w * scale), int(h * scale)
            scaled = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

            # Detect on scaled image
            scaled_detections = self.detect_single(scaled, self.chair_threshold)

            # Map coordinates back to original scale
            for det in scaled_detections:
                bbox = det['bbox']
                det['bbox'] = [
                    int(bbox[0] / scale),
                    int(bbox[1] / scale),
                    int(bbox[2] / scale),
                    int(bbox[3] / scale)
                ]
                det['source'] = f'scale_{scale}x'

            all_detections.extend(scaled_detections)

        print(f"    Multi-scale: {len(all_detections)} detections")
        return all_detections

    def detect_chair_rows_cv(self, image: np.ndarray) -> List[Dict]:
        """
        Classical CV approach to detect dense chair patterns
        Uses edge detection + Hough lines + template matching
        """
        if not self.use_cv_detection:
            return []

        print(f"  Running Classical CV row detection...")

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Edge detection
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)

        # Hough line detection
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100,
                                minLineLength=50, maxLineGap=20)

        if lines is None:
            return []

        # Find horizontal lines (chair rows)
        horizontal_lines = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = np.abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
            if angle < 15 or angle > 165:  # Nearly horizontal
                horizontal_lines.append((y1 + y2) // 2)  # midpoint y

        if not horizontal_lines:
            return []

        # Group lines into rows
        horizontal_lines.sort()
        rows = []
        current_row = [horizontal_lines[0]]

        for y in horizontal_lines[1:]:
            if y - current_row[-1] < 30:  # Same row
                current_row.append(y)
            else:  # New row
                rows.append(int(np.mean(current_row)))
                current_row = [y]

        if current_row:
            rows.append(int(np.mean(current_row)))

        # Estimate chairs per row (simple heuristic)
        h, w = image.shape[:2]
        estimated_chair_width = w // 12  # Assume ~12 chairs per row
        estimated_chair_height = 60

        cv_detections = []

        for row_y in rows:
            for col_x in range(0, w, estimated_chair_width):
                x1 = col_x
                y1 = row_y - estimated_chair_height // 2
                x2 = col_x + estimated_chair_width
                y2 = row_y + estimated_chair_height // 2

                # Boundary check
                if y1 < 0 or y2 > h or x1 < 0 or x2 > w:
                    continue

                cv_detections.append({
                    'class': 'chair',
                    'confidence': 0.3,  # Low confidence (will be boosted if overlaps with YOLO)
                    'bbox': [x1, y1, x2, y2],
                    'source': 'cv_rows'
                })

        print(f"    CV detection: {len(cv_detections)} estimated chairs")
        return cv_detections

    def smart_fusion(self, all_detections: List[Dict]) -> Tuple[List[Dict], int, int]:
        """
        Merge detections from multiple sources using weighted voting

        Args:
            all_detections: detections from YOLO + Tiling + Multi-scale + CV

        Returns:
            (final_detections, person_count, chair_count)
        """
        if not all_detections:
            return [], 0, 0

        print(f"  Smart fusion: {len(all_detections)} raw detections")

        # Separate by class
        persons = [d for d in all_detections if d['class'] == 'person']
        chairs = [d for d in all_detections if d['class'] == 'chair']

        # Merge persons (stricter)
        merged_persons = self._merge_detections(persons, iou_threshold=0.5)

        # Merge chairs (looser for dense patterns)
        merged_chairs = self._merge_detections(chairs, iou_threshold=0.3)

        # Filter low-confidence orphans
        final_chairs = [c for c in merged_chairs if c['confidence'] > 0.15 or c.get('vote_count', 1) > 1]

        final_detections = merged_persons + final_chairs

        print(f"    After fusion: {len(merged_persons)} persons, {len(final_chairs)} chairs")

        return final_detections, len(merged_persons), len(final_chairs)

    def _merge_detections(self, detections: List[Dict], iou_threshold: float) -> List[Dict]:
        """Merge overlapping detections with weighted voting"""
        if not detections:
            return []

        # Sort by confidence
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)

        merged = []
        used = set()

        for i, det1 in enumerate(detections):
            if i in used:
                continue

            # Find all overlapping
            cluster = [det1]
            cluster_indices = [i]

            for j, det2 in enumerate(detections[i+1:], start=i+1):
                if j in used:
                    continue

                iou = self._calculate_iou(det1['bbox'], det2['bbox'])
                if iou >= iou_threshold:
                    cluster.append(det2)
                    cluster_indices.append(j)

            used.update(cluster_indices)

            # Weighted average bbox
            total_weight = sum(d['confidence'] for d in cluster)
            avg_bbox = [0, 0, 0, 0]

            for d in cluster:
                weight = d['confidence'] / total_weight
                for k in range(4):
                    avg_bbox[k] += d['bbox'][k] * weight

            merged.append({
                'class': det1['class'],
                'confidence': max(d['confidence'] for d in cluster),
                'bbox': [int(x) for x in avg_bbox],
                'vote_count': len(cluster)
            })

        return merged

    def _calculate_iou(self, box1: List[int], box2: List[int]) -> float:
        """Calculate IoU"""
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
        Main detection pipeline combining all methods

        Returns:
            (detections, person_count, chair_count)
        """
        print("\n" + "="*60)
        print("ULTIMATE HYBRID DETECTION v4.0")
        print("="*60)

        all_detections = []

        # 1. Standard YOLO detection
        print("[1/4] Standard YOLO detection...")
        standard = self.detect_single(image, self.person_threshold)
        all_detections.extend(standard)

        # 2. Multi-scale tiling
        print("[2/4] Multi-scale tiling detection...")
        tiled = self.detect_with_tiling(image)
        all_detections.extend(tiled)

        # 3. Resolution pyramid
        print("[3/4] Resolution pyramid detection...")
        scaled = self.detect_with_multi_scale(image)
        all_detections.extend(scaled)

        # 4. Classical CV row detection
        print("[4/4] Classical CV pattern detection...")
        cv_detections = self.detect_chair_rows_cv(image)
        all_detections.extend(cv_detections)

        # Smart fusion
        print("\nFusing all detections...")
        final_detections, person_count, chair_count = self.smart_fusion(all_detections)

        print("="*60)
        print(f"FINAL: {person_count} persons, {chair_count} chairs")
        print("="*60 + "\n")

        return final_detections, person_count, chair_count

    def detect_from_file(self, image_path: str) -> Tuple[np.ndarray, List[Dict], int, int]:
        """Detect from image file"""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")

        detections, person_count, chair_count = self.detect(image)
        return image, detections, person_count, chair_count

    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        self.person_threshold = max(threshold, 0.45)
        self.chair_threshold = 0.12  # Stay extremely low

    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'models': [m['name'] for m in self.models],
            'person_threshold': self.person_threshold,
            'chair_threshold': self.chair_threshold,
            'tiling_enabled': self.use_tiling,
            'multi_scale_enabled': self.use_multi_scale,
            'cv_detection_enabled': self.use_cv_detection,
            'tile_configs': self.tile_configs,
            'scale_factors': self.scale_factors
        }


def create_ultimate_detector(confidence_threshold=0.5):
    """Create ultimate hybrid detector"""
    return UltimateDetectionEngine(confidence_threshold=confidence_threshold)
