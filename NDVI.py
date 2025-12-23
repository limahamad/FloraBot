import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib import cm

# -----------------------------
# Helpers
# -----------------------------
def classify_state(mean_v: float) -> str:
    """
    Classify plant state from a (scaled) mean NDVI value.
    NOTE: This matches your original function where mean NDVI was multiplied by 10.
    """
    if mean_v < 0.20:
        return "Sparse / Stressed"
    elif mean_v < 0.50:
        return "Moderate"
    elif mean_v < 0.80:
        return "Healthy / Dense"
    else:
        return "Very Dense / Lush"

def ndvi_from_rgb(frame_bgr: np.ndarray, assume_b_is_nir: bool = True) -> np.ndarray:
    """
    Compute NDVI from a BGR frame assuming:
      - Red = channel 2
      - NIR = channel 0 (B) if assume_b_is_nir=True, else channel 1 (G)
    Returns NDVI in [-1, 1] as float32.
    """
    # Convert BGR (OpenCV) → RGB for clarity
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    R = rgb[:, :, 0]
    NIR = rgb[:, :, 2] if not assume_b_is_nir else rgb[:, :, 2]  # keep consistent with original Pillow (R=0,G=1,B=2)
    # The user's original code used PIL (RGB) and took NIR from arr[:,:,2] if assume_b_is_nir.
    # Here we already have rgb; channel 2 is B in this rgb array we created from BGR.
    # So to exactly mirror the original logic:
    # - R = rgb[:,:,0]
    # - NIR = rgb[:,:,2] (the B channel in this rgb array) when assume_b_is_nir=True
    if assume_b_is_nir:
        NIR = rgb[:, :, 2]  # using B as NIR (to match original "B channel = NIR" assumption)
    else:
        NIR = rgb[:, :, 1]  # else use G as NIR (as in your original fallback)

    ndvi = (NIR - R) / (NIR + R + 1e-6)
    ndvi = np.clip(ndvi, -1.0, 1.0).astype(np.float32)
    return ndvi

def apply_matplotlib_colormap(ndvi: np.ndarray,
                              vmin: float = 0.001,
                              vcenter: float = 0.08,
                              vmax: float = 0.1,
                              cmap_name: str = "RdYlGn") -> np.ndarray:
    """
    Map NDVI to a color heatmap using Matplotlib (like your image version).
    Returns an 8-bit BGR image ready for OpenCV.
    """
    # Build the TwoSlopeNorm to emphasize the range you used
    norm = TwoSlopeNorm(vmin=vmin, vcenter=vcenter, vmax=vmax)
    cmap = cm.get_cmap(cmap_name)

    # Get RGBA in [0,1]
    rgba = cmap(norm(ndvi))
    rgb = (rgba[..., :3] * 255.0).astype(np.uint8)  # drop alpha
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return bgr

def overlay_text(panel_bgr: np.ndarray, mean_ndvi_scaled: float, state: str) -> np.ndarray:
    """
    Draw NDVI stats on the frame (top-left) with a soft background box.
    Adds EP, NStress, SWFAC, LAI, and IStage computed from raw NDVI.

    Parameters
    ----------
    panel_bgr : np.ndarray
        BGR frame to annotate.
    mean_ndvi_scaled : float
        Your script's mean NDVI value (scaled ×10). We'll convert back to raw NDVI in [0,1].
    state : str
        Plant state string.
    """
    out = panel_bgr.copy()

    # --- Convert scaled mean to raw NDVI in [0, 1] (fallback if already raw) ---
    # If caller passes ~0-1, keep it; if they pass ~0-10 (your script), divide by 10.
    ndvi_raw = mean_ndvi_scaled / 10.0 if mean_ndvi_scaled > 1.5 else mean_ndvi_scaled
    ndvi_raw = float(np.clip(ndvi_raw, 0.0, 1.0))

    # --- Extra metrics from ndvi_raw ---
    # EP piecewise via interpolation
    ep = float(np.interp(ndvi_raw, [0.2, 0.4, 0.6, 0.8, 0.95], [0.5, 1, 3, 5, 8]))

    # Nutrient stress proxy (clamped to [0,1])
    nstres = float(np.clip(1 - (ndvi_raw - 0.2) / (0.9 - 0.2), 0.0, 1.0))

    # Soil water stress factor (0=no stress, 1=max stress) — clamped to [0,1]
    swfac = float(np.clip(1 - ndvi_raw, 0.0, 1.0))

    # Leaf Area Index (can be <0 for very low NDVI; clamp at 0)
    lai = float(max(0.0, 6.37 * ndvi_raw - 0.65))

    # Growth stage bucket from NDVI
    if 0.75 <= ndvi_raw <= 0.85:
        istage = 3
    elif 0.70 <= ndvi_raw < 0.75:
        istage = 4
    elif 0.60 <= ndvi_raw < 0.70:
        istage = 5
    elif 0.40 <= ndvi_raw < 0.60:
        istage = 6
    else:
        istage = None

    # --- Compose multi-line text ---
    # Show both raw and scaled for clarity
    line1 = f"NDVI: {ndvi_raw:.2f}    State: {state}"
    line2 = f"EP: {ep:.2f}   NStress: {nstres:.2f}   SWFAC: {swfac:.2f}"
    line3 = f"LAI: {lai:.2f}   IStage: {('-' if istage is None else istage)}"
    lines = [line1, line2, line3]

    # --- Text/box layout ---
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 1
    line_gap = 6  # px between lines
    pad = 10
    x0, y0 = 12, 20  # top-left start (before applying line height)

    # Compute box size (max width across lines, total height)
    widths = []
    heights = []
    for t in lines:
        (tw, th), _ = cv2.getTextSize(t, font, font_scale, thickness)
        widths.append(tw)
        heights.append(th)
    box_w = max(widths) + 2 * pad
    box_h = sum(heights) + (len(lines) - 1) * line_gap + 2 * pad

    # Top-left corner for box, align so first baseline is at y = y0 + heights[0]
    x_box = x0
    y_box = y0

    # Draw translucent white box
    overlay = out.copy()
    cv2.rectangle(
        overlay,
        (x_box, y_box),
        (x_box + box_w, y_box + box_h),
        (255, 255, 255),
        -1
    )
    cv2.addWeighted(overlay, 0.65, out, 0.35, 0, out)

    # Draw lines
    y = y_box + pad + heights[0]  # baseline of first line
    for t, h in zip(lines, heights):
        # Optional subtle outline for readability
        cv2.putText(out, t, (x_box + pad, y), font, font_scale, (0, 0, 0), thickness + 1, cv2.LINE_AA)
        cv2.putText(out, t, (x_box + pad, y), font, font_scale, (10, 10, 10), thickness, cv2.LINE_AA)
        y += h + line_gap

    return out

# -----------------------------
# Main video processor
# -----------------------------
def ndvi_video_heatmap(
    input_video: str,
    output_video: str,
    assume_b_is_nir: bool = True,
    vmin: float = 0.02,
    vcenter: float = 0.08,
    vmax: float = 0.10,
    codec_fourcc: str = "mp4v",
    resize_to: tuple | None = None
):
    """
    Read a video, compute NDVI per frame, colorize with RdYlGn (TwoSlopeNorm),
    overlay mean NDVI + state, and write to output_video.
    """
    in_path = Path(input_video)
    out_path = Path(output_video)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(in_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open input video: {in_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if resize_to is not None:
        out_w, out_h = resize_to
    else:
        out_w, out_h = width, height

    fourcc = cv2.VideoWriter_fourcc(*codec_fourcc)
    writer = cv2.VideoWriter(str(out_path), fourcc, fps, (out_w, out_h), True)
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open output video for writing: {out_path}")

    frame_idx = 0
    running_means = []
    count = 0
    try:
        while True:
            count +=1
            ret, frame_bgr = cap.read()
            if (not ret) :
                break

            if resize_to is not None and (frame_bgr.shape[1] != out_w or frame_bgr.shape[0] != out_h):
                frame_bgr = cv2.resize(frame_bgr, (out_w, out_h), interpolation=cv2.INTER_AREA)

            # Compute NDVI
            ndvi = ndvi_from_rgb(frame_bgr, assume_b_is_nir=assume_b_is_nir)

            # Mean NDVI (scaled ×10 to match your original script)
            mean_ndvi_scaled = float(np.nanmean(ndvi) * 10.0)
            running_means.append(mean_ndvi_scaled)
            state = classify_state(mean_ndvi_scaled)

            # Colorize
            heat_bgr = apply_matplotlib_colormap(
                ndvi, cmap_name="RdYlGn"
            )

            # Overlay text
            heat_bgr = overlay_text(heat_bgr, mean_ndvi_scaled, state)

            # Write
            writer.write(heat_bgr)
            frame_idx += 1

    finally:
        cap.release()
        writer.release()

    overall_mean = float(np.mean(running_means)) if running_means else float("nan")
    print(f"[DONE] Wrote: {out_path}")
    print(f"Frames processed: {frame_idx}, FPS: {fps:.2f}")
    print(f"Average of per-frame Mean NDVI (scaled×10): {overall_mean:.3f}")

# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate NDVI heatmap video with stats overlay.")
    parser.add_argument("--input", "-i", required=True, help="Path to input video (e.g., .mp4, .avi)")
    parser.add_argument("--output", "-o", required=True, help="Path to output video (e.g., .mp4)")
    parser.add_argument("--assume_b_is_nir", action="store_true",
                        help="Assume Blue channel carries NIR (to mirror your original script).")
    parser.add_argument("--vmin", type=float, default=0.02, help="TwoSlopeNorm vmin (default 0.02)")
    parser.add_argument("--vcenter", type=float, default=0.08, help="TwoSlopeNorm vcenter (default 0.08)")
    parser.add_argument("--vmax", type=float, default=0.10, help="TwoSlopeNorm vmax (default 0.10)")
    parser.add_argument("--fourcc", type=str, default="mp4v", help="Output codec fourcc (e.g., mp4v, avc1, XVID)")
    parser.add_argument("--resize", type=str, default="",
                        help="Resize output as WxH (e.g., 1280x720). Empty=keep source size.")
    args = parser.parse_args()

    if args.resize:
        try:
            w, h = map(int, args.resize.lower().split("x"))
            resize_to = (w, h)
        except Exception:
            raise ValueError("Invalid --resize format. Use like: 1280x720")
    else:
        resize_to = None

    ndvi_video_heatmap(
        input_video=args.input,
        output_video=args.output,
        assume_b_is_nir=True,
        vmin=args.vmin, vcenter=args.vcenter, vmax=args.vmax,
        codec_fourcc=args.fourcc,
        resize_to=resize_to
    )
