"""
Image Preprocessing, Annotation, and Crop Extraction Module
"""

from typing import List, Tuple, Dict, Any, Optional
import cv2
import numpy as np
from PIL import Image


def get_image_dimensions(image_np: np.ndarray) -> Tuple[int, int, int]:
    """
    Get height, width, and channels from image array.

    Args:
        image_np (np.ndarray): Image array.

    Returns:
        Tuple[int, int, int]: Height, Width, Channels.
    """
    if len(image_np.shape) == 2:
        return image_np.shape[0], image_np.shape[1], 1
    return image_np.shape[0], image_np.shape[1], image_np.shape[2]


def extract_crop(
    image_np: np.ndarray,
    bbox: Tuple[int, int, int, int],
    padding: int = 5
) -> Optional[np.ndarray]:
    """
    Safely extract a cropped region of interest (ROI) from an image.

    Args:
        image_np (np.ndarray): Source image array.
        bbox (Tuple[int, int, int, int]): Bounding box coordinates (xmin, ymin, xmax, ymax).
        padding (int): Pixel margin to expand around the cropped region.

    Returns:
        Optional[np.ndarray]: Cropped region as numpy array, or None if crop dimensions are invalid.
    """
    h, w = image_np.shape[:2]
    xmin, ymin, xmax, ymax = bbox

    # Apply padding and constrain to image bounds
    ymin_pad = max(0, ymin - padding)
    ymax_pad = min(h, ymax + padding)
    xmin_pad = max(0, xmin - padding)
    xmax_pad = min(w, xmax + padding)

    crop = image_np[ymin_pad:ymax_pad, xmin_pad:xmax_pad]

    if crop.size == 0 or crop.shape[0] == 0 or crop.shape[1] == 0:
        return None

    return crop


def convert_bgr_to_rgb(bgr_image: np.ndarray) -> np.ndarray:
    """
    Converts BGR numpy image to RGB layout.

    Args:
        bgr_image (np.ndarray): BGR image array.

    Returns:
        np.ndarray: RGB formatted image array.
    """
    return cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)


def get_annotated_image(
    yolo_result: Any,
    line_width: int = 3,
    show_labels: bool = True,
    show_conf: bool = True
) -> Image.Image:
    """
    Renders and retrieves an annotated PIL image using the YOLO plot API.

    Args:
        yolo_result (Any): Single YOLO inference result item.
        line_width (int): Bounding box thickness.
        show_labels (bool): Toggle displaying class names.
        show_conf (bool): Toggle displaying confidence values.

    Returns:
        Image.Image: The annotated image in PIL format.
    """
    # yolo_result.plot returns standard BGR image
    annotated_bgr = yolo_result.plot(
        line_width=line_width,
        labels=show_labels,
        conf=show_conf
    )
    annotated_rgb = convert_bgr_to_rgb(annotated_bgr)
    return Image.fromarray(annotated_rgb)
