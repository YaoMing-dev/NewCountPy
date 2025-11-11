"""
Test ULTRA Detection Engine on sample images
This is the MOST POWERFUL detection configuration
"""
import sys
import os
import cv2

sys.path.insert(0, 'src')

from detection_engine_ultra import UltraDetectionEngine
from utils import draw_detections

def test_image(detector, image_path, expected_persons, expected_chairs):
    """Test detection on single image"""
    print(f"\n{'='*70}")
    print(f"Testing: {os.path.basename(image_path)}")
    print(f"Expected: {expected_persons} người, {expected_chairs} ghế")
    print(f"{'='*70}")

    try:
        image, detections, person_count, chair_count = detector.detect_from_file(image_path)

        print(f"\n✓ DETECTED: {person_count} người, {chair_count} ghế")

        # Calculate accuracy
        person_acc = min(person_count, expected_persons) / max(person_count, expected_persons, 1) * 100 if expected_persons > 0 else 100
        chair_acc = min(chair_count, expected_chairs) / max(chair_count, expected_chairs, 1) * 100 if expected_chairs > 0 else 100

        print(f"\nAccuracy:")
        print(f"  Người: {person_acc:.1f}% ({person_count}/{expected_persons})")
        print(f"  Ghế: {chair_acc:.1f}% ({chair_count}/{expected_chairs})")

        # Show detection details
        persons = [d for d in detections if d['class'] == 'person']
        chairs = [d for d in detections if d['class'] == 'chair']

        if persons:
            avg_conf = sum(d['confidence'] for d in persons) / len(persons)
            print(f"\nPerson stats:")
            print(f"  Average confidence: {avg_conf:.3f}")
            print(f"  Confidence range: {min(d['confidence'] for d in persons):.3f} - {max(d['confidence'] for d in persons):.3f}")

        if chairs:
            avg_conf = sum(d['confidence'] for d in chairs) / len(chairs)
            voted = sum(d.get('vote_count', 1) for d in chairs)
            print(f"\nChair stats:")
            print(f"  Average confidence: {avg_conf:.3f}")
            print(f"  Confidence range: {min(d['confidence'] for d in chairs):.3f} - {max(d['confidence'] for d in chairs):.3f}")
            print(f"  Total votes: {voted} (ensemble agreement)")

        # Save annotated image
        annotated = draw_detections(image, detections, person_count, chair_count)
        output_path = f"ultra_test_{os.path.basename(image_path)}"
        cv2.imwrite(output_path, annotated)
        print(f"\n✓ Saved: {output_path}")

        return person_count, chair_count, person_acc, chair_acc

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 0, 0, 0, 0


def main():
    print("╔" + "═"*68 + "╗")
    print("║" + " "*10 + "COUNTPY - ULTRA DETECTION ENGINE TEST" + " "*21 + "║")
    print("╚" + "═"*68 + "╝")
    print()
    print("Configuration:")
    print("  • Ensemble: YOLOv8x + YOLOv8l (best models)")
    print("  • TTA: Flip + Brightness + Darkness variants")
    print("  • Chair threshold: 0.15 (ULTRA-LOW)")
    print("  • Person threshold: 0.45")
    print("  • Advanced preprocessing: CLAHE + Bilateral + Sharpen")
    print("  • Weighted voting aggregation")
    print()
    print("This may take 2-3 minutes per image (downloading models)...")
    print()

    # Create ultra detector
    detector = UltraDetectionEngine(confidence_threshold=0.5)
    print(f"\n✓ Ultra Engine ready with {len(detector.models)} models")
    print()

    # Test cases
    test_cases = [
        ('images/anh-4-9373.jpg', 6, 0, "Wedding photo (no chairs)"),
        ('images/568677177_1482446360550459_9070595791275541991_n.jpg', 7, 35, "Outdoor event (white-red chairs)"),
        ('images/520930511_1395234479271648_8673526278983965867_n.jpg', 1, 100, "Indoor hall (white-blue chairs)"),
        ('images/519947042_1395234509271645_4903075351368848264_n.jpg', 3, 55, "BLACK CHAIRS - Critical test"),
        ('images/561178812_1477587644369664_2504529724535585844_n.jpg', 6, 65, "Mixed chairs (white-red + plastic)"),
    ]

    total_p_detected = 0
    total_p_expected = 0
    total_c_detected = 0
    total_c_expected = 0
    total_p_acc = 0
    total_c_acc = 0

    for image_path, exp_p, exp_c, desc in test_cases:
        print(f"\n{'#'*70}")
        print(f"# {desc}")
        print(f"{'#'*70}")

        if os.path.exists(image_path):
            p, c, p_acc, c_acc = test_image(detector, image_path, exp_p, exp_c)
            total_p_detected += p
            total_p_expected += exp_p
            total_c_detected += c
            total_c_expected += exp_c
            total_p_acc += p_acc
            total_c_acc += c_acc
        else:
            print(f"✗ File not found: {image_path}")

    # Final summary
    print(f"\n{'='*70}")
    print("FINAL SUMMARY")
    print(f"{'='*70}")
    print(f"\nTotal detections:")
    print(f"  Người: {total_p_detected} detected / {total_p_expected} expected")
    print(f"  Ghế:  {total_c_detected} detected / {total_c_expected} expected")

    overall_p_acc = (total_p_acc / len(test_cases)) if test_cases else 0
    overall_c_acc = (total_c_acc / len(test_cases)) if test_cases else 0

    print(f"\nAverage accuracy:")
    print(f"  Người: {overall_p_acc:.1f}%")
    print(f"  Ghế:  {overall_c_acc:.1f}%")

    # Chair detection rate
    chair_rate = (total_c_detected / total_c_expected * 100) if total_c_expected > 0 else 0
    print(f"\nChair detection rate: {chair_rate:.1f}%")

    if chair_rate >= 85:
        print("\n✓✓✓ EXCELLENT! Detection rate >= 85%")
    elif chair_rate >= 75:
        print("\n✓✓ GOOD! Detection rate >= 75%")
    elif chair_rate >= 60:
        print("\n✓ ACCEPTABLE! Detection rate >= 60%")
    else:
        print("\n⚠ NEEDS IMPROVEMENT! Detection rate < 60%")

    print()
    print("Visual results saved as ultra_test_*.jpg")
    print()
    print(f"{'='*70}")


if __name__ == '__main__':
    main()
