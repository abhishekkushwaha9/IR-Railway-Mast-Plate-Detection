"""
Dataset Merge Utility for YOLO OCR Datasets
This script parses, standardizes, and merges multiple YOLO formatted directories
into a single combined partition split dataset.
"""

import argparse
import os
import shutil
from pathlib import Path
from typing import List, Set, Dict, Any
import yaml


def create_output_structure(output_dir: Path) -> None:
    """
    Creates standard YOLO split folder structure: train, valid, and test partitions.

    Args:
        output_dir (Path): Base output path.
    """
    for split in ["train", "valid", "test"]:
        (output_dir / split / "images").mkdir(parents=True, exist_ok=True)
        (output_dir / split / "labels").mkdir(parents=True, exist_ok=True)


def parse_class_names(dataset_path: Path) -> List[str]:
    """
    Reads the dataset names list out of the source data.yaml descriptor.

    Args:
        dataset_path (Path): Path to the dataset directory containing data.yaml.

    Returns:
        List[str]: List of standardized class names.
    """
    yaml_file = dataset_path / "data.yaml"
    if not yaml_file.exists():
        return ["plate"]

    try:
        with open(yaml_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        names = data.get("names", ["plate"])
        if isinstance(names, dict):
            return list(names.values())
        if isinstance(names, list):
            return names
    except Exception as e:
        print(f"Warning: Failed to load class names from {yaml_file}: {e}")

    return ["plate"]


def merge_datasets(
    dataset_dirs: List[Path],
    output_dir: Path,
    image_extensions: Set[str]
) -> int:
    """
    Iterates through dataset sources, copies images and labels to target structures,
    and returns total count of processed elements.

    Args:
        dataset_dirs (List[Path]): List of folder paths to merge.
        output_dir (Path): Target merge destination directory.
        image_extensions (Set[str]): File formats permitted for copying.

    Returns:
        int: Total processed image files copied.
    """
    counter = 0

    for dataset in dataset_dirs:
        if not dataset.exists():
            print(f"Warning: Dataset path does not exist, skipping: {dataset}")
            continue

        print(f"Processing: {dataset.name} ...")

        for split in ["train", "valid", "test"]:
            img_dir = dataset / split / "images"
            lbl_dir = dataset / split / "labels"

            if not img_dir.exists():
                continue

            for img_file in img_dir.iterdir():
                if img_file.suffix.lower() not in image_extensions:
                    continue

                # Define new standardized file naming
                new_stem = f"img_{counter:06d}"
                new_image_name = f"{new_stem}{img_file.suffix}"

                # Target copy paths
                dest_image = output_dir / split / "images" / new_image_name
                shutil.copy2(img_file, dest_image)

                # Copy corresponding label file if exists
                lbl_file = lbl_dir / f"{img_file.stem}.txt"
                if lbl_file.exists():
                    dest_label = output_dir / split / "labels" / f"{new_stem}.txt"
                    shutil.copy2(lbl_file, dest_label)

                counter += 1

    return counter


def write_meta_descriptor(
    output_dir: Path,
    classes: List[str]
) -> None:
    """
    Generates standard data.yaml configurations descriptor for YOLO training.

    Args:
        output_dir (Path): Target directory.
        classes (List[str]): List of classes.
    """
    meta_path = output_dir / "data.yaml"
    yaml_data: Dict[str, Any] = {
        "path": str(output_dir.resolve()),
        "train": "train/images",
        "val": "valid/images",
        "test": "test/images",
        "nc": len(classes),
        "names": classes
    }

    try:
        with open(meta_path, "w", encoding="utf-8") as f:
            yaml.dump(yaml_data, f, sort_keys=False)
        print(f"Successfully wrote config metadata: {meta_path}")
    except Exception as e:
        print(f"Error writing YOLO dataset configuration file: {e}")


def main() -> None:
    """
    CLI Parser and runtime orchestrator.
    """
    parser = argparse.ArgumentParser(
        description="Standardized dataset aggregator utility for YOLO labels formats."
    )

    parser.add_argument(
        "--inputs",
        type=str,
        nargs="+",
        default=[
            r"C:\Users\abhis\Downloads\OCR1.v1i.yolov8",
            r"C:\Users\abhis\Downloads\OCR2.v1i.yolov8",
            r"C:\Users\abhis\Downloads\ocr3.v1i.yolov8",
            r"C:\Users\abhis\Downloads\OCR4.v1i.yolov8"
        ],
        help="Space-separated list of dataset root folder paths to merge."
    )

    parser.add_argument(
        "--output",
        type=str,
        default=r"C:\Users\abhis\Downloads\Merged_OCR_Dataset",
        help="Target folder for outputting merged training splits."
    )

    args = parser.parse_args()

    input_paths = [Path(p) for p in args.inputs]
    output_path = Path(args.output)

    # Allowed image file types
    valid_exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

    print("🚀 Starting YOLO Dataset Consolidation Tool...")
    print(f"Target Destination: {output_path}")

    # 1. Structure destination directory
    create_output_structure(output_path)

    # 2. Extract and standardize categories mapping from first valid inputs
    class_names = ["plate"]
    for path in input_paths:
        if path.exists():
            class_names = parse_class_names(path)
            break

    # 3. Merge folders
    total_copies = merge_datasets(input_paths, output_path, valid_exts)
    print(f"Process complete. Copied {total_copies} total image instances.")

    # 4. Generate data descriptor config YAML
    write_meta_descriptor(output_path, class_names)


if __name__ == "__main__":
    main()
