# segment_single_leaf_sam.py
import os
import glob
import argparse
import cv2
import numpy as np
import torch
from pathlib import Path

# SAM
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator

def overlay_mask_on_image(image_rgb, mask, alpha=0.5):
    """Return an overlay visualization (image + translucent green mask)."""
    overlay = image_rgb.copy()
    color = np.array([0, 255, 0], dtype=np.uint8)  # green
    overlay[mask] = (alpha * color + (1 - alpha) * overlay[mask]).astype(np.uint8)
    return overlay

def keep_leaf_black_background(image_rgb, mask, leaf_is_one=True):
    """
    Keep only the leaf pixels, set background to black.
    - image_rgb: HxWx3 uint8 RGB
    - mask: HxW bool or uint8 (0/1 or 0/255)
    - leaf_is_one: True if mask==1/255 means leaf; False if mask==0 means leaf
    """
    # normalize to boolean where True means leaf
    if mask.dtype != np.bool_:
        mask_bool = mask > 0
    else:
        mask_bool = mask

    if not leaf_is_one:
        mask_bool = ~mask_bool  # invert if your mask marks background instead of leaf

    out = np.zeros_like(image_rgb)           # background black
    out[mask_bool] = image_rgb[mask_bool]    # keep leaf pixels
    return out

def select_single_leaf_mask(masks, strategy="score"):
    """
    Choose a single mask from SAM results.
    strategy:
      - "largest": mask with largest area (good for single-leaf images)
      - "score": highest predicted_iou (alternate)
    """
    if len(masks) == 0:
        return None
    if strategy == "score":
        best = max(masks, key=lambda m: m.get("predicted_iou", 0))
    else:
        best = max(masks, key=lambda m: m["area"])
    return best

def postprocess_mask(mask_bool, open_ksize=3, close_ksize=5):
    """
    Light morphological cleanup to smooth the leaf mask.
    """
    mask_uint = (mask_bool.astype(np.uint8) * 255)
    if open_ksize > 0:
        k1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_ksize, open_ksize))
        mask_uint = cv2.morphologyEx(mask_uint, cv2.MORPH_OPEN, k1)
    if close_ksize > 0:
        k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_ksize, close_ksize))
        mask_uint = cv2.morphologyEx(mask_uint, cv2.MORPH_CLOSE, k2)
    return mask_uint > 0

def process_folder(
    input_dir: str,
    output_dir: str,
    sam_checkpoint: str,
    model_type: str = "vit_b",
    device: str = "cuda" if torch.cuda.is_available() else "cpu",
    strategy: str = "score",
):
    os.makedirs(output_dir, exist_ok=True)

    # Load SAM
    print(f"Loading SAM ({model_type}) from {sam_checkpoint} on {device} …")
    sam = sam_model_registry[model_type](checkpoint=sam_checkpoint)
    sam.to(device=device)
    mask_generator = SamAutomaticMaskGenerator(
        model=sam,
        points_per_side=12,        # denser proposals → better for thin leaves
        pred_iou_thresh=0.88,
        stability_score_thresh=0.92,
        crop_n_layers=0,
        crop_n_points_downscale_factor=2,
        min_mask_region_area=200    # filter tiny blobs
    )

    # Find images
    exts = ("*.JPG", "*.jpeg", "*.png", "*.bmp", "*.tif", "*.tiff", "*.webp")
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(input_dir, e)))
    files = sorted(files)
    if not files:
        print("No images found. Check your input_dir.")
        return

    print(f"Found {len(files)} images.")
    for img_path in files:
        name = Path(img_path).stem
        out_mask_path = os.path.join(output_dir, f"{name}_mask.png")
        out_overlay_path = os.path.join(output_dir, f"{name}_overlay.png")
        out_cutout_path = os.path.join(output_dir, f"{name}_cutout.png")

        # Read image (BGR → RGB)
        bgr = cv2.imread(img_path, cv2.IMREAD_COLOR)
        if bgr is None:
            print(f"Warning: failed to read {img_path}, skipping.")
            continue
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

        # Generate masks
        masks = mask_generator.generate(rgb)

        # Choose single leaf mask
        best = select_single_leaf_mask(masks, strategy=strategy)
        if best is None:
            print(f"No masks returned for {img_path}.")
            continue

        # Convert to boolean mask and clean up
        mask = best["segmentation"].astype(bool)
        mask = postprocess_mask(mask, open_ksize=3, close_ksize=5)

        # Save binary mask (uint8 0/255)
        mask_u8 = (mask.astype(np.uint8) * 255)
        # cv2.imwrite(out_mask_path, mask_u8)

        # Create overlay for visualization
        # overlay = overlay_mask_on_image(rgb, mask, alpha=0.5)
        overlay = keep_leaf_black_background(rgb, mask)
        cv2.imwrite(out_overlay_path, cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))

        # Create cutout (background to white)
        # cutout = rgb.copy()
        # background_color = np.array([255, 255, 255], dtype=np.uint8)
        # cutout[~mask] = background_color
        # cv2.imwrite(out_cutout_path, cv2.cvtColor(cutout, cv2.COLOR_RGB2BGR))

        area = mask.sum()
        print(f"[OK] {name}: mask area={area} → saved:\n  - {out_mask_path}\n  - {out_overlay_path}\n  - {out_cutout_path}")

    print("Done.")

def parse_args():
    ap = argparse.ArgumentParser(description="Segment a single leaf per image using SAM (automatic mode).")
    ap.add_argument("--input_dir", required=True, help="Folder of input images (each with one leaf).")
    ap.add_argument("--output_dir", required=True, help="Where to save masks/overlays/cutouts.")
    ap.add_argument("--sam_checkpoint", required=True, help="Path to SAM checkpoint (e.g., sam_vit_b_01ec64.pth).")
    ap.add_argument("--model_type", default="vit_b", choices=["default", "vit_b", "vit_l", "vit_h"],
                    help="SAM model type matching the checkpoint. 'default' aliases to 'vit_b'.")
    ap.add_argument("--device", default="cpu", help="'cuda', 'cpu', or 'auto' (auto picks cuda if available).")
    ap.add_argument("--strategy", default="score", choices=["largest", "score"],
                    help="How to pick the single mask: largest area or highest predicted IoU.")
    return ap.parse_args()

if __name__ == "__main__":
    args = parse_args()
    model_type = "vit_b" if args.model_type in ["default", "vit_b"] else args.model_type
    if args.device == "auto":
        device = "cpu" if torch.cuda.is_available() else "cpu"
    else:
        device = args.device

    process_folder(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        sam_checkpoint=args.sam_checkpoint,
        model_type=model_type,
        device=device,
        strategy=args.strategy,
    )
