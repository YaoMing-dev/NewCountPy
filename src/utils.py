"""
Utility functions for CountPy-Counter
"""
import os
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
from PIL import Image


def get_project_root():
    """Get the project root directory"""
    return Path(__file__).parent.parent


def ensure_dir(directory):
    """Ensure directory exists, create if not"""
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_timestamp():
    """Get current timestamp string"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_display_timestamp():
    """Get formatted timestamp for display"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def save_image(image, directory, filename=None):
    """
    Save image to directory with optional filename

    Args:
        image: numpy array or PIL Image
        directory: directory path to save
        filename: optional filename, auto-generate if None

    Returns:
        saved file path
    """
    ensure_dir(directory)

    if filename is None:
        filename = f"img_{get_timestamp()}.jpg"

    filepath = os.path.join(directory, filename)

    if isinstance(image, np.ndarray):
        cv2.imwrite(filepath, image)
    else:
        image.save(filepath)

    return filepath


def resize_image_keep_aspect(image, max_width=800, max_height=600):
    """
    Resize image while keeping aspect ratio

    Args:
        image: numpy array (OpenCV format)
        max_width: maximum width
        max_height: maximum height

    Returns:
        resized image
    """
    h, w = image.shape[:2]

    # Calculate scaling factor
    scale = min(max_width / w, max_height / h, 1.0)

    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

    return image


def cv2_to_pixmap(cv_image):
    """
    Convert OpenCV image to QPixmap

    Args:
        cv_image: numpy array (OpenCV BGR format)

    Returns:
        QPixmap
    """
    from PyQt5.QtGui import QImage, QPixmap

    # Convert BGR to RGB
    rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
    h, w, ch = rgb_image.shape
    bytes_per_line = ch * w

    qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
    return QPixmap.fromImage(qt_image)


def draw_detections(image, detections, person_count, chair_count, show_conf=True):
    """
    Draw bounding boxes on image

    Args:
        image: numpy array (OpenCV BGR format)
        detections: list of detection results from YOLO
        person_count: number of persons detected
        chair_count: number of chairs detected
        show_conf: whether to show confidence scores

    Returns:
        annotated image
    """
    annotated = image.copy()

    # Define colors (BGR format)
    PERSON_COLOR = (0, 255, 0)  # Green for persons
    CHAIR_COLOR = (0, 0, 255)   # Red for chairs

    for det in detections:
        x1, y1, x2, y2 = map(int, det['bbox'])
        conf = det['confidence']
        class_name = det['class']

        # Choose color based on class
        color = PERSON_COLOR if class_name == 'person' else CHAIR_COLOR

        # Draw bounding box
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

        # Draw label
        if show_conf:
            label = f"{class_name}: {conf:.2f}"
        else:
            label = class_name

        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
        label_y = max(y1 - 10, label_size[1])

        cv2.rectangle(annotated, (x1, label_y - label_size[1] - 5),
                     (x1 + label_size[0], label_y), color, -1)
        cv2.putText(annotated, label, (x1, label_y - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    # Draw summary at top
    summary = f"Nguoi: {person_count} | Ghe: {chair_count}"
    cv2.rectangle(annotated, (10, 10), (300, 50), (0, 0, 0), -1)
    cv2.putText(annotated, summary, (20, 35),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    return annotated


def get_supported_image_formats():
    """Get list of supported image formats"""
    return ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']


def is_image_file(filepath):
    """Check if file is a supported image"""
    ext = os.path.splitext(filepath)[1].lower()
    return ext in get_supported_image_formats()


def format_number(num):
    """Format number with thousand separators"""
    return f"{num:,}"
