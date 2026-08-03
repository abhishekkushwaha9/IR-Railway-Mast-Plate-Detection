# 🚗 High-Performance YOLO11 License Plate Detection Hub

[![Python Version](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit App](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![YOLO11](https://img.shields.io/badge/Ultralytics-YOLO11-bluevi?style=flat-square&logo=google-colab&logoColor=white)](https://github.com/ultralytics/ultralytics)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer--Vision-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

A state-of-the-art Computer Vision dashboard designed to test and inspect license plate detection models. This project features a modern, responsive **Glassmorphism Dark UI** built in Streamlit and leverages **YOLO11** (PyTorch/ONNX inference backend) to locate, annotate, and crop license plates.

---

## 🌟 Key Features

*   **Modern Dark Glassmorphism UI:** Stunning, responsive interface styled with custom CSS gradients, glassy card structures, responsive tables, and elegant sidebar parameters.
*   **Real-time Inference Configuration:** Adjust **Confidence** and **Intersection-over-Union (IoU)** thresholds on-the-fly, along with bounding box line thickness and class labels.
*   **Dual-View Image Inspection:** Swap between an interactive side-by-side (Original vs. Detection) comparison and full-sized output previews.
*   **Extraction & Plate Gallery:** Crops and isolates detected plate regions dynamically, showing individual cards with their exact confidence scores.
*   **Multi-Format Export System:** 
    *   💾 Download annotated output images as JPEGs.
    *   📦 Export a consolidated ZIP archive of all cropped license plates.
    *   📊 Export detection coordinate data tables directly as CSV.
    *   🧬 Download structured metadata (coordinates, confidence, dims) in JSON.
*   **System Diagnostics & Performance Metrics:** Monitors PyTorch CUDA GPU acceleration, system RAM, hardware specs, precise model inference times (ms), and frame-rate conversions (FPS).
*   **Clean Modular Architecture:** Decoupled layout, utility serialization, diagnostics, and image processing modules with complete type hint coverage and docstrings.

---

## 📁 Repository Directory Structure

```
ir_plate_dataset/
├── app.py                     # Main Streamlit dashboard orchestrator
├── src/                       # Core python package modules
│   ├── __init__.py            # Package details & version exposure
│   ├── model.py               # Model initialization, inference cached loaders, device diagnostics
│   ├── image_processing.py    # Custom crop extraction, size checks, colorspaces conversion
│   ├── utils.py               # Serializers for CSV, JSON, and in-memory ZIP crops archiving
│   └── styles.py              # Custom glassmorphic CSS rules injections
├── best.pt                    # YOLO PyTorch model weights
├── merge_yolo_datasets.py     # Clean CLI utility script to combine multi-source dataset splits
├── .gitignore                 # Standard environments and weights ignore rules
└── README.md                  # Comprehensive portfolio documentation
```

---

## 🚀 Quick Start & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/yolo-license-plate-detection.git
cd yolo-license-plate-detection
```

### 2. Set Up a Virtual Environment & Install Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Install required libraries
pip install -r requirements.txt
```
*(Dependencies include: `streamlit`, `ultralytics`, `opencv-python`, `numpy`, `pillow`, `pandas`, `pyyaml`, `psutil`)*

### 3. Load Model Weights
By default, the application checks the workspace directory for `best.pt` or fallback path. Ensure your trained PyTorch weights file (`.pt`) or exported ONNX model (`.onnx`) is placed in the project root.

### 4. Run the Streamlit Application
```bash
streamlit run app.py
```

---

## 📊 Analytics and Performance Controls

The sidebar dynamically detects your system's hardware configurations. Running on CUDA-enabled GPUs yields accelerated inference, tracking metrics directly in the main panel:
*   **Inference Time (ms):** Displays GPU/CPU compute execution latency.
*   **Processing Rate (FPS):** Live frame rate projection.
*   **Target Device:** Live detection of active compute resources (`CPU` or `GPU (CUDA)`).

---

## 🛡️ License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.
