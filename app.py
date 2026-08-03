"""
YOLO IR Railway Mast Plate Detection Hub - Modern Streamlit Application
"""

import io
import os
import time
from typing import List, Tuple, Dict, Any, Optional

import cv2
import numpy as np
import pandas as pd
from PIL import Image
import streamlit as st

# Import custom package modules
from src.styles import apply_custom_style
from src.model import YOLOModelManager, get_system_diagnostics
from src.image_processing import extract_crop, get_annotated_image
from src.utils import (
    build_detection_dataframe,
    export_dataframe_to_csv,
    export_detections_to_json,
    create_zipped_crops,
)

# Set page configuration
st.set_page_config(
    page_title="IR Railway Mast Plate Detection Hub",
    page_icon="🚂",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_uploaded_image(uploaded_file: Any) -> Optional[np.ndarray]:
    """
    Safely load an uploaded image into a NumPy array.

    Args:
        uploaded_file (Any): The file uploaded through st.file_uploader.

    Returns:
        Optional[np.ndarray]: Image as numpy array (RGB) or None if loading failed.
    """
    try:
        image_bytes = uploaded_file.read()
        pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return np.array(pil_img)
    except Exception as e:
        st.error(f"Error reading image file: {str(e)}")
        return None


def main() -> None:
    # Apply modern glassmorphism custom styles
    apply_custom_style()

    # Title & Subtitle
    st.markdown('<h1 class="main-title">🚂 IR Railway Mast Plate Detection Hub</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="main-subtitle">A high-performance AI recognition dashboard for Indian Railways Overhead Equipment (OHE) mast plates, powered by Python, YOLO11, OpenCV, and ONNX.</p>',
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------------------------
    # Sidebar: Model and System Configurations
    # --------------------------------------------------------------------------
    st.sidebar.markdown("### ⚙️ Inference Controls")

    # Find model weights in workspace with fallback
    default_model_path = "best.pt"
    if not os.path.exists(default_model_path) and os.name == "nt":
        fallback_path = r"C:\Users\abhis\Downloads\ir_plate_dataset\best.pt"
        if os.path.exists(fallback_path):
            default_model_path = fallback_path

    model_path = st.sidebar.text_input(
        "Weights File Path",
        value=default_model_path,
        help="Path to YOLO PyTorch (.pt) or ONNX (.onnx) weights.",
    )

    conf_thresh = st.sidebar.slider(
        "Confidence Threshold",
        min_value=0.01,
        max_value=1.00,
        value=0.25,
        step=0.01,
        help="Filters detections by confidence percentage.",
    )

    iou_thresh = st.sidebar.slider(
        "IoU (NMS) Threshold",
        min_value=0.01,
        max_value=1.00,
        value=0.45,
        step=0.05,
        help="NMS overlap threshold to eliminate duplicate boxes.",
    )

    st.sidebar.markdown("### 🎨 Bounding Box Styles")
    line_width = st.sidebar.slider(
        "Box Thickness",
        min_value=1,
        max_value=10,
        value=3,
        help="Line width for annotated bounding boxes."
    )
    show_labels = st.sidebar.checkbox("Display Class Labels", value=True)
    show_conf = st.sidebar.checkbox("Display Confidence", value=True)

    # Load Model Manager
    model_manager = YOLOModelManager(model_path)
    with st.sidebar:
        with st.spinner("Initializing YOLO Network..."):
            loaded, err = model_manager.load()

    if not loaded:
        st.error(f"❌ Model Loading Failed:\n{err}")
        st.info("💡 Adjust the model weights path in the sidebar settings.")
        return

    # Model and Device specifications in sidebar
    st.sidebar.success("🎉 YOLO Model Loaded Successfully!")

    # Model Info Expander
    metadata = model_manager.get_model_metadata()
    with st.sidebar.expander("ℹ️ Model Architecture Info"):
        st.markdown(f"**Task Type:** `{metadata.get('Task')}`")
        st.markdown(f"**Weights File:** `{metadata.get('Weights File')}`")
        st.markdown(f"**Classes Count:** `{metadata.get('Classes Count')}`")
        st.markdown("**Mapped Classes:**")
        for cid, cname in metadata.get("Classes Map", {}).items():
            st.markdown(f"- `{cid}`: `{cname}`")

    # Diagnostics Info Expander
    diagnostics = get_system_diagnostics()
    with st.sidebar.expander("💻 Hardware & System Diagnostics"):
        for key, val in diagnostics.items():
            st.markdown(f"**{key}:** `{val}`")

    # --------------------------------------------------------------------------
    # Main Dashboard: Upload Panel
    # --------------------------------------------------------------------------
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drag and drop vehicle image here",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
        help="Formats: JPEG, PNG, BMP, WEBP",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    if uploaded_file is None:
        st.info("📌 Ready for analysis. Upload a vehicle image above to begin detection.")
        return

    # Load image data
    img_np = load_uploaded_image(uploaded_file)
    if img_np is None:
        return

    # Run Prediction
    with st.spinner("Analyzing image... Running YOLO Inference..."):
        res, metrics, err = model_manager.predict(
            image=img_np,
            conf_thresh=conf_thresh,
            iou_thresh=iou_thresh,
            line_width=line_width,
            show_labels=show_labels,
            show_conf=show_conf,
        )

    if err:
        st.error(f"Prediction Error: {err}")
        return

    # Process and build results
    boxes = res.boxes
    num_detections = len(boxes) if boxes is not None else 0

    # Annotated Image Rendering
    annotated_pil = get_annotated_image(
        yolo_result=res,
        line_width=line_width,
        show_labels=show_labels,
        show_conf=show_conf
    )

    # --------------------------------------------------------------------------
    # Summary Metrics Row (Inside Glassmorphism Layout)
    # --------------------------------------------------------------------------
    st.markdown("### 📊 Inference Analytics")
    m1, m2, m3, m4, m5 = st.columns(5)

    with m1:
        st.metric("Detections", num_detections)

    with m2:
        top_conf = (
            f"{float(boxes.conf.max()):.2%}"
            if num_detections > 0 and boxes.conf is not None
            else "0.00%"
        )
        st.metric("Highest Conf", top_conf)

    with m3:
        avg_conf = (
            f"{float(boxes.conf.mean()):.2%}"
            if num_detections > 0 and boxes.conf is not None
            else "0.00%"
        )
        st.metric("Average Conf", avg_conf)

    with m4:
        st.metric("Inference Time", f"{metrics.get('inference_time_ms', 0.0):.1f} ms")

    with m5:
        st.metric("Processing Rate", f"{metrics.get('fps', 0.0):.1f} FPS")

    # --------------------------------------------------------------------------
    # Visualization: Before vs After & Side-by-Side
    # --------------------------------------------------------------------------
    st.markdown("### 🎨 Visual Inspections")
    tab1, tab2 = st.tabs(
        ["📷 Side-by-Side Comparison", "🎯 Output Display (Full Size)"]
    )

    with tab1:
        col_before, col_after = st.columns(2)
        with col_before:
            st.markdown("**Original Vehicle Image**")
            st.image(img_np, use_container_width=True)
        with col_after:
            st.markdown("**YOLO Annotated Detection**")
            st.image(annotated_pil, use_container_width=True)

    with tab2:
        st.image(annotated_pil, use_container_width=True)

    # --------------------------------------------------------------------------
    # Detailed Detections, Crops, and Downloads
    # --------------------------------------------------------------------------
    det_list: List[Dict[str, Any]] = []
    cropped_plates_gallery: List[Tuple[int, str, float, Image.Image]] = []

    if num_detections > 0 and boxes is not None:
        # Build coordinates list and crop regions
        for i, box in enumerate(boxes):
            cls_id = int(box.cls[0].item())
            cls_name = model_manager.model.names.get(cls_id, str(cls_id))
            conf_val = float(box.conf[0].item())
            xyxy = box.xyxy[0].cpu().numpy().astype(int)
            xmin, ymin, xmax, ymax = map(int, xyxy)

            # Width and height calculations
            bbox_width = xmax - xmin
            bbox_height = ymax - ymin

            det_list.append({
                "Detection ID": i + 1,
                "Class Name": cls_name,
                "Confidence Score": conf_val,
                "Xmin": xmin,
                "Ymin": ymin,
                "Xmax": xmax,
                "Ymax": ymax,
                "Width (px)": bbox_width,
                "Height (px)": bbox_height,
            })

            # Safe crop extraction
            crop_arr = extract_crop(img_np, (xmin, ymin, xmax, ymax), padding=5)
            if crop_arr is not None:
                crop_pil = Image.fromarray(crop_arr)
                cropped_plates_gallery.append((i + 1, cls_name, conf_val, crop_pil))

        df_detections = build_detection_dataframe(det_list)

        # Display Crops Gallery
        if cropped_plates_gallery:
            st.markdown("### 🔍 Extracted OHE Mast Plates")
            num_crops = len(cropped_plates_gallery)
            cols = st.columns(min(num_crops, 5))
            for idx, (det_num, cname, cscore, crop_img) in enumerate(cropped_plates_gallery):
                with cols[idx % 5]:
                    # Design card with markdown + image
                    st.markdown(
                        f"""
                        <div class="gallery-card">
                            <span class="badge badge-info">ID #{det_num}</span>
                            <span class="badge badge-success">{cscore:.1%}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.image(crop_img, use_container_width=True)

        # Display Dataframe
        st.markdown("### 📋 Detection Details Table")
        st.dataframe(
            df_detections.style.format({"Confidence Score": "{:.2%}"}),
            use_container_width=True,
        )

        # --------------------------------------------------------------------------
        # Export Actions Panel
        # --------------------------------------------------------------------------
        st.markdown("### 💾 Export & Downloads")
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        exp_col1, exp_col2, exp_col3, exp_col4 = st.columns(4)

        # 1. Annotated image download
        buf = io.BytesIO()
        annotated_pil.save(buf, format="JPEG", quality=95)
        byte_annotated = buf.getvalue()
        with exp_col1:
            st.download_button(
                label="🖼️ Download Annotated Image",
                data=byte_annotated,
                file_name=f"annotated_{uploaded_file.name}",
                mime="image/jpeg",
            )

        # 2. Crops ZIP file download
        zip_bytes = create_zipped_crops(cropped_plates_gallery)
        with exp_col2:
            st.download_button(
                label="📦 Download Crops (ZIP)",
                data=zip_bytes,
                file_name=f"cropped_plates_{os.path.splitext(uploaded_file.name)[0]}.zip",
                mime="application/zip",
            )

        # 3. CSV download
        csv_bytes = export_dataframe_to_csv(df_detections)
        with exp_col3:
            st.download_button(
                label="📊 Download Table (CSV)",
                data=csv_bytes,
                file_name=f"detections_{os.path.splitext(uploaded_file.name)[0]}.csv",
                mime="text/csv",
            )

        # 4. JSON download
        json_str = export_detections_to_json(det_list)
        with exp_col4:
            st.download_button(
                label="🧬 Download Metadata (JSON)",
                data=json_str,
                file_name=f"detections_{os.path.splitext(uploaded_file.name)[0]}.json",
                mime="application/json",
            )
        st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.warning(
            "⚠️ No OHE mast plates detected with current settings. Try decreasing the Confidence Threshold in the sidebar."
        )


if __name__ == "__main__":
    main()
