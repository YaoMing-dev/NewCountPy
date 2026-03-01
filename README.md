# CountAI — AI-Powered People & Chair Counter

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white&style=flat-square" />
  <img src="https://img.shields.io/badge/YOLOv8-Ultralytics-FF6F00?style=flat-square" />
  <img src="https://img.shields.io/badge/PyTorch-CPU-EE4C2C?logo=pytorch&logoColor=white&style=flat-square" />
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-1F6AA5?style=flat-square" />
  <img src="https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square" />
</p>

A desktop application that uses an ensemble of YOLOv8 models to automatically detect and count people and chairs in images, video frames, and live camera feeds. Built for event capacity planning, facility occupancy monitoring, and attendance verification.

---

## How It Works

```
Image Input
    │
    ▼
Advanced Preprocessing
(CLAHE, bilateral filter, shadow enhancement, unsharp mask)
    │
    ▼
Ensemble Detection  ──────────────────────────────────────┐
    ├─ YOLOv8x  (weight 1.0) + TTA (4 augmentations)     │
    ├─ YOLOv8l  (weight 0.9) + TTA                       │
    └─ YOLOv8s  fallback (weight 0.7)                    │
                                                          │
    ▼                                                     │
Tiled Detection (640×640 tiles, 25% overlap)              │
(for dense or small objects)                              │
    │                                                     │
    ▼                                                     │
Weighted Voting & IoU Aggregation  ◄──────────────────────┘
    ├─ Person threshold: 0.45, IoU: 0.40
    └─ Chair threshold:  0.12, IoU: 0.30
    │
    ▼
Output: annotated image + count + SQLite record + CSV/Excel export
```

**Test Time Augmentation (TTA):** each model runs on 4 image variants (original, horizontal flip, brightness +20%, brightness −15%) and predictions are merged before voting.

---

## Features

**Detection**
- Ensemble of YOLOv8x + YOLOv8l (auto-downloaded on first run, ~215 MB)
- Test Time Augmentation (TTA) for improved accuracy on difficult images
- Tiled inference for detecting densely packed or small chairs
- Class-specific confidence thresholds tuned for real-world scenes
- Preprocessing pipeline: LAB color space, CLAHE histogram equalization, bilateral filtering

**Interface (4 tabs)**
- **Image tab** — Load a single image, adjust detection threshold with a slider, view annotated result
- **Camera tab** — Live webcam feed with on-demand detection (single frame capture)
- **Batch tab** — Process entire folders; outputs CSV/Excel summary and annotated images
- **History tab** — Browse past detections with search and filter; re-open saved results

**Data & Export**
- All detections stored in a local SQLite database (`data/countpy.db`)
- Export results to CSV or Excel (pandas + openpyxl)
- Annotated images saved to `history/`

**Distribution**
- Ships as a standalone Windows EXE (~600 MB, built with PyInstaller)
- No Python installation required for end users

---

## Tech Stack

| Category | Technology |
|---|---|
| **AI / Detection** | YOLOv8 (Ultralytics), ensemble + TTA |
| **Deep Learning** | PyTorch 2.1.2 (CPU) |
| **Computer Vision** | OpenCV 4.8+ |
| **GUI** | CustomTkinter 5.2+ |
| **Image Processing** | Pillow 10+ |
| **Database** | SQLite (built-in) |
| **Data Export** | pandas 2.0+, openpyxl 3.1+ |
| **Build / Distribution** | PyInstaller 6.0+ with UPX compression |

---

## Project Structure

```
CountAI_App/
├── src/
│   ├── main.py                      # Entry point: init DB, launch GUI
│   ├── detection_engine_ultra.py    # Ensemble detection pipeline (TTA, tiling, voting)
│   ├── database.py                  # SQLite CRUD (detection_history, detection_details)
│   ├── utils.py                     # Shared helpers
│   └── gui/
│       ├── app.py                   # Main window, 4-tab layout
│       ├── image_tab.py             # Single image detection
│       ├── camera_tab.py            # Live camera capture
│       ├── batch_tab.py             # Folder batch processing
│       └── history_tab.py          # History viewer with search
├── models/                          # YOLO model cache (auto-downloaded)
├── data/                            # SQLite database + CSV exports
├── history/                         # Saved annotated images
├── hooks/
│   └── hook-customtkinter.py        # PyInstaller hook for CustomTkinter assets
├── requirements.txt
├── build_exe.bat                    # Build standalone EXE
└── install_all.bat                  # One-click dependency installer
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Windows (EXE build), or any OS for running from source

### Install from source

```bash
git clone https://github.com/YaoMing-dev/CountAI_App.git
cd CountAI_App

pip install -r requirements.txt

# Install PyTorch CPU separately (avoids pulling CUDA build)
pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cpu
```

### Run

```bash
python src/main.py
```

On first launch, YOLOv8 models (~215 MB) are downloaded automatically.

### Build standalone EXE (Windows)

```bash
build_exe.bat
# Output: dist/CountPy-Counter.exe (~600 MB)
```

---

## Database Schema

```sql
detection_history (
    id           INTEGER PRIMARY KEY,
    timestamp    TEXT,
    source_path  TEXT,
    person_count INTEGER,
    chair_count  INTEGER,
    model_used   TEXT,
    duration_ms  INTEGER
)

detection_details (
    id         INTEGER PRIMARY KEY,
    history_id INTEGER REFERENCES detection_history(id),
    class_name TEXT,
    confidence REAL,
    bbox_x     REAL,
    bbox_y     REAL,
    bbox_w     REAL,
    bbox_h     REAL
)
```

---

## Performance Notes

- All AI inference runs on background threads — UI remains responsive during detection
- Models are lazy-loaded on the first detection request, not at startup
- Tiled detection improves recall for densely arranged chairs
- Chair confidence threshold is set intentionally low (0.12) to maximize recall over precision

---

## License

[MIT](LICENSE) © [YaoMing-dev](https://github.com/YaoMing-dev)
