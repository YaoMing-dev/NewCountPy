"""
Test script to verify enhanced detection on sample images
"""
import sys
import os
import cv2

sys.path.insert(0, 'src')

from detection_engine_v2 import EnhancedDetectionEngine
from utils import draw_detections

def test_image(detector, image_path, expected_persons, expected_chairs):
    """Test detection on single image"""
    print(f"\n{'='*60}")
    print(f"Testing: {os.path.basename(image_path)}")
    print(f"Expected: {expected_persons} người, {expected_chairs} ghế")
    print(f"{'='*60}")

    try:
        image, detections, person_count, chair_count = detector.detect_from_file(image_path)

        print(f"✓ Detected: {person_count} người, {chair_count} ghế")

        # Calculate accuracy
        person_accuracy = (min(person_count, expected_persons) / max(person_count, expected_persons, 1)) * 100 if expected_persons > 0 else 100
        chair_accuracy = (min(chair_count, expected_chairs) / max(chair_count, expected_chairs, 1)) * 100 if expected_chairs > 0 else 100

        print(f"  Người: {person_accuracy:.1f}% accuracy")
        print(f"  Ghế: {chair_accuracy:.1f}% accuracy")

        # Show detections with confidence
        persons = [d for d in detections if d['class'] == 'person']
        chairs = [d for d in detections if d['class'] == 'chair']

        if persons:
            avg_person_conf = sum(d['confidence'] for d in persons) / len(persons)
            print(f"  Avg person confidence: {avg_person_conf:.2f}")

        if chairs:
            avg_chair_conf = sum(d['confidence'] for d in chairs) / len(chairs)
            print(f"  Avg chair confidence: {avg_chair_conf:.2f}")

        # Save annotated image
        annotated = draw_detections(image, detections, person_count, chair_count)
        output_path = f"test_output_{os.path.basename(image_path)}"
        cv2.imwrite(output_path, annotated)
        print(f"✓ Saved: {output_path}")

        return person_count, chair_count

    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return 0, 0


def main():
    print("╔════════════════════════════════════════════════════════════╗")
    print("║       COUNTPY-COUNTER - TEST ENHANCED DETECTION            ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    print("Loading Enhanced Detection Engine with YOLOv8s...")
    print("Features:")
    print("  ✓ Image preprocessing (CLAHE + sharpening)")
    print("  ✓ Multi-threshold detection (lower for chairs)")
    print("  ✓ Duplicate removal (NMS)")
    print()

    # Create enhanced detector
    detector = EnhancedDetectionEngine(model_name='yolov8s.pt', confidence_threshold=0.5)
    print(f"✓ Model loaded: {detector.model_name}")
    print(f"✓ Preprocessing: {detector.enable_preprocessing}")
    print()

    # Test cases: (path, expected_persons, expected_chairs)
    test_cases = [
        ('images/anh-4-9373.jpg', 6, 0),
        ('images/568677177_1482446360550459_9070595791275541991_n.jpg', 7, 35),
        ('images/520930511_1395234479271648_8673526278983965867_n.jpg', 1, 100),
        ('images/519947042_1395234509271645_4903075351368848264_n.jpg', 3, 55),
        ('images/561178812_1477587644369664_2504529724535585844_n.jpg', 6, 65),
    ]

    total_person_detected = 0
    total_person_expected = 0
    total_chair_detected = 0
    total_chair_expected = 0

    for image_path, expected_persons, expected_chairs in test_cases:
        if os.path.exists(image_path):
            p, c = test_image(detector, image_path, expected_persons, expected_chairs)
            total_person_detected += p
            total_person_expected += expected_persons
            total_chair_detected += c
            total_chair_expected += expected_chairs
        else:
            print(f"\n✗ File not found: {image_path}")

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"Total Persons: {total_person_detected} detected / {total_person_expected} expected")
    print(f"Total Chairs: {total_chair_detected} detected / {total_chair_expected} expected")

    person_accuracy = (min(total_person_detected, total_person_expected) / max(total_person_detected, total_person_expected, 1)) * 100
    chair_accuracy = (min(total_chair_detected, total_chair_expected) / max(total_chair_detected, total_chair_expected, 1)) * 100

    print(f"\nOverall Accuracy:")
    print(f"  Người: {person_accuracy:.1f}%")
    print(f"  Ghế: {chair_accuracy:.1f}%")
    print()
    print("Check test_output_*.jpg files for visual results!")
    print()


if __name__ == '__main__':
    main()
