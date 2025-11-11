"""
Test Ultimate Detection Engine v4.0
Specifically tests on the failing high-angle dense chair image
"""
import os
import sys
import cv2
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from detection_engine_ultimate import UltimateDetectionEngine
from utils import draw_detections, save_image, get_project_root


def test_single_image(engine, image_path, output_path):
    """Test detection on a single image"""
    print(f"\n{'='*70}")
    print(f"Testing: {os.path.basename(image_path)}")
    print('='*70)

    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"❌ Failed to load image: {image_path}")
        return None

    h, w = image.shape[:2]
    print(f"Image size: {w}x{h}")

    # Detect
    start_time = time.time()
    detections, person_count, chair_count = engine.detect(image)
    elapsed = time.time() - start_time

    print(f"\n{'='*70}")
    print(f"RESULTS:")
    print(f"  Persons: {person_count}")
    print(f"  Chairs: {chair_count}")
    print(f"  Total detections: {len(detections)}")
    print(f"  Time: {elapsed:.2f}s")
    print('='*70)

    # Draw and save
    result_image = draw_detections(image, detections, person_count, chair_count)
    save_image(result_image, output_path)
    print(f"\n✓ Result saved to: {output_path}")

    return {
        'persons': person_count,
        'chairs': chair_count,
        'time': elapsed,
        'detections': len(detections)
    }


def main():
    """Main test function"""
    print("\n" + "="*70)
    print("ULTIMATE DETECTION ENGINE v4.0 - TEST SUITE")
    print("="*70)
    print("\nHybrid AI + Classical CV approach")
    print("Target: Dense, high-angle, occluded chairs (event halls)")
    print()

    # Initialize engine
    print("Initializing Ultimate Detection Engine...")
    engine = UltimateDetectionEngine(confidence_threshold=0.5)
    print(f"\n✓ Engine loaded")
    print(f"  Models: {[m['name'] for m in engine.models]}")
    print(f"  Person threshold: {engine.person_threshold}")
    print(f"  Chair threshold: {engine.chair_threshold}")
    print(f"  Tiling: {engine.tile_configs}")
    print(f"  Scale factors: {engine.scale_factors}")

    # Test images
    images_dir = os.path.join(get_project_root(), 'images')

    # Priority test: The failing image
    critical_image = "520930511_1395234479271648_8673526278983965867_n.jpg"
    critical_path = os.path.join(images_dir, critical_image)

    if os.path.exists(critical_path):
        print(f"\n{'='*70}")
        print("🎯 CRITICAL TEST: High-angle dense chairs (520930511...)")
        print("Expected: ~100 white-blue chairs from bird's eye view")
        print('='*70)

        output_path = os.path.join(get_project_root(), 'ultimate_test_CRITICAL.jpg')
        result = test_single_image(engine, critical_path, output_path)

        if result and result['chairs'] > 0:
            detection_rate = (result['chairs'] / 100) * 100  # Assume ~100 chairs
            print(f"\n📊 Estimated detection rate: {detection_rate:.1f}%")

            if result['chairs'] >= 90:
                print("✅ EXCELLENT: Detected 90+ chairs!")
            elif result['chairs'] >= 70:
                print("✓ GOOD: Detected 70+ chairs")
            elif result['chairs'] >= 50:
                print("⚠️  MODERATE: Detected 50+ chairs (needs improvement)")
            else:
                print("❌ POOR: Detected <50 chairs (major issue)")
    else:
        print(f"\n⚠️  Critical test image not found: {critical_path}")

    # Test other images
    print(f"\n\n{'='*70}")
    print("Testing other sample images...")
    print('='*70)

    test_images = [
        "451473514_475063895232868_6326931597318769827_n.jpg",  # Wedding (no chairs)
        "453243165_482097354529522_7820030906926331929_n.jpg",  # Outdoor white-red
        "453336766_477551151650809_2399551099894076968_n.jpg",  # Indoor white-blue
        "453554464_480088394730418_1990903686055050652_n.jpg",  # Black chairs (hard)
    ]

    results = []
    for img_name in test_images:
        img_path = os.path.join(images_dir, img_name)
        if os.path.exists(img_path):
            output_name = f"ultimate_test_{img_name}"
            output_path = os.path.join(get_project_root(), output_name)
            result = test_single_image(engine, img_path, output_path)
            if result:
                results.append({'image': img_name, **result})
        else:
            print(f"\n⚠️  Image not found: {img_path}")

    # Summary
    print(f"\n\n{'='*70}")
    print("TEST SUMMARY")
    print('='*70)

    if results:
        print(f"\n{'Image':<50} | {'Persons':<7} | {'Chairs':<7} | {'Time':<8}")
        print("-" * 70)
        for r in results:
            img_short = r['image'][:47] + "..." if len(r['image']) > 50 else r['image']
            print(f"{img_short:<50} | {r['persons']:<7} | {r['chairs']:<7} | {r['time']:.2f}s")

        avg_time = sum(r['time'] for r in results) / len(results)
        total_persons = sum(r['persons'] for r in results)
        total_chairs = sum(r['chairs'] for r in results)

        print("-" * 70)
        print(f"{'TOTALS':<50} | {total_persons:<7} | {total_chairs:<7} | {avg_time:.2f}s avg")

    print("\n" + "="*70)
    print("✓ Test complete! Check output images for visual verification.")
    print("="*70)
    print()


if __name__ == '__main__':
    main()
