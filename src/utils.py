"""
Data Export Serialization, Zipping, and Formatting Utilities
"""

import io
import json
import zipfile
from typing import List, Dict, Any, Tuple
import pandas as pd
from PIL import Image


def build_detection_dataframe(detections: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Convert a raw detection dictionary list into a formatted Pandas DataFrame.

    Args:
        detections (List[Dict[str, Any]]): List of detection attributes.

    Returns:
        pd.DataFrame: Formatted DataFrame.
    """
    if not detections:
        return pd.DataFrame()
    return pd.DataFrame(detections)


def export_dataframe_to_csv(df: pd.DataFrame) -> bytes:
    """
    Convert a Pandas DataFrame into a CSV byte string.

    Args:
        df (pd.DataFrame): Dataframe of detection data.

    Returns:
        bytes: CSV encoded UTF-8 byte stream.
    """
    if df.empty:
        return b""
    return df.to_csv(index=False).encode("utf-8")


def export_detections_to_json(detections: List[Dict[str, Any]]) -> str:
    """
    Convert list of detection dictionaries to pretty-printed JSON.

    Args:
        detections (List[Dict[str, Any]]): List of detections.

    Returns:
        str: Pretty printed JSON string representation.
    """
    return json.dumps(detections, indent=4)


def create_zipped_crops(
    cropped_images: List[Tuple[int, str, float, Image.Image]]
) -> bytes:
    """
    Compress cropped plate PIL images into an in-memory ZIP archive.

    Args:
        cropped_images (List[Tuple[int, str, float, Image.Image]]):
            List of tuples of format (detection_number, class_name, confidence_score, crop_image_pil)

    Returns:
        bytes: Raw zip file byte contents.
    """
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for idx, (det_num, cname, score, pil_img) in enumerate(cropped_images):
            # Save PIL image to byte array as PNG
            img_byte_arr = io.BytesIO()
            pil_img.save(img_byte_arr, format="PNG")
            img_bytes = img_byte_arr.getvalue()

            # Generate descriptive filename
            filename = f"detection_{det_num}_{cname}_{score:.4f}.png"

            # Write file into the zip
            zip_file.writestr(filename, img_bytes)

    return zip_buffer.getvalue()
