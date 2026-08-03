"""
YOLO Model Manager and System Diagnostics Module
"""

import os
import platform
import time
from typing import Dict, Any, Tuple, Optional
import numpy as np
import torch
from ultralytics import YOLO
import streamlit as st


class YOLOModelManager:
    """Manager class to load YOLO models and run inference with performance metrics."""

    def __init__(self, model_path: str) -> None:
        """
        Initialize the manager with a target model path.

        Args:
            model_path (str): Filepath to PyTorch (.pt) or ONNX (.onnx) YOLO weights.
        """
        self.model_path = model_path
        self.model: Optional[YOLO] = None

    @staticmethod
    @st.cache_resource(show_spinner=False)
    def _cached_load(model_path: str) -> Tuple[Optional[YOLO], Optional[str]]:
        """
        Cached helper function to load weights.

        Args:
            model_path (str): Filepath to the model.

        Returns:
            Tuple[Optional[YOLO], Optional[str]]: The loaded YOLO model and any error string.
        """
        if not os.path.exists(model_path):
            return None, f"Model file not found at: {model_path}"
        try:
            model = YOLO(model_path)
            return model, None
        except Exception as e:
            return None, f"Exception occurred while loading YOLO model: {str(e)}"

    def load(self) -> Tuple[bool, Optional[str]]:
        """
        Load and initialize the YOLO model.

        Returns:
            Tuple[bool, Optional[str]]: Success status and error message (if any).
        """
        model, err = self._cached_load(self.model_path)
        if err:
            return False, err
        self.model = model
        return True, None

    def predict(
        self,
        image: np.ndarray,
        conf_thresh: float = 0.25,
        iou_thresh: float = 0.45,
        line_width: int = 3,
        show_labels: bool = True,
        show_conf: bool = True
    ) -> Tuple[Optional[Any], Dict[str, float], Optional[str]]:
        """
        Run object detection on the input image.

        Args:
            image (np.ndarray): Input BGR or RGB image as numpy array.
            conf_thresh (float): Bounding box confidence filter threshold.
            iou_thresh (float): Non-Maximum Suppression (NMS) intersection over union threshold.
            line_width (int): Target border thickness.
            show_labels (bool): Toggle drawing class tags.
            show_conf (bool): Toggle drawing confidence scores.

        Returns:
            Tuple[Optional[Any], Dict[str, float], Optional[str]]:
                - Prediction results object from YOLO.
                - Performance metrics dictionary (inference_time_ms, fps).
                - Error string if prediction fails.
        """
        if self.model is None:
            return None, {}, "Model is not loaded. Call load() first."

        try:
            # Record start time using high-resolution performance counter
            start_time = time.perf_counter()

            results = self.model.predict(
                source=image,
                conf=conf_thresh,
                iou=iou_thresh,
                line_width=line_width,
                show_labels=show_labels,
                show_conf=show_conf,
                verbose=False
            )

            end_time = time.perf_counter()
            inference_time_ms = (end_time - start_time) * 1000.0
            fps = 1000.0 / inference_time_ms if inference_time_ms > 0 else 0.0

            metrics = {
                "inference_time_ms": inference_time_ms,
                "fps": fps
            }

            return results[0], metrics, None

        except Exception as e:
            return None, {}, f"Model inference error: {str(e)}"

    def get_model_metadata(self) -> Dict[str, Any]:
        """
        Extract architecture details from the loaded YOLO model.

        Returns:
            Dict[str, Any]: Model details like classes, class count, and task type.
        """
        if self.model is None:
            return {"Status": "Not Loaded"}

        return {
            "Task": getattr(self.model, "task", "detect"),
            "Weights File": os.path.basename(self.model_path),
            "Classes Count": len(self.model.names),
            "Classes Map": self.model.names
        }


def get_system_diagnostics() -> Dict[str, str]:
    """
    Get system diagnostics, OS information, PyTorch version, and CUDA status.

    Returns:
        Dict[str, str]: A dictionary populated with diagnostic metadata.
    """
    diagnostics = {
        "Operating System": f"{platform.system()} {platform.release()}",
        "Python Version": platform.python_version(),
        "PyTorch Version": torch.__version__,
        "CUDA Available": "Yes" if torch.cuda.is_available() else "No",
    }

    if torch.cuda.is_available():
        diagnostics["CUDA Device"] = torch.cuda.get_device_name(0)
        diagnostics["Target Device"] = "GPU (CUDA)"
    else:
        diagnostics["Target Device"] = "CPU"

    # Try to import psutil dynamically for total RAM info
    try:
        import psutil
        mem = psutil.virtual_memory()
        diagnostics["System Memory (RAM)"] = f"{mem.total / (1024**3):.2f} GB"
    except ImportError:
        diagnostics["System Memory (RAM)"] = "N/A"

    return diagnostics
