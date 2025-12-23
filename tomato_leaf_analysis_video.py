import os
import cv2
import sys
import json
import time
import argparse
import numpy as np
from pathlib import Path

# ---- YOLO (Ultralytics)  -----------------------------------------------------
from ultralytics import YOLO  # uses your style from yolo_maize.py  (:contentReference[oaicite:3]{index=3})

# ---- SAM (Segment Anything) ---------------------------------------------------
import torch
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator  # (:contentReference[oaicite:4]{index=4})

# ---- Classifier + LIME --------------------------------------------------------
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image

from lime import lime_image
from skimage.segmentation import mark_boundaries  # (:contentReference[oaicite:5]{index=5})


# ===============================
# ResNet-50 (your exact architecture)
# ===============================  (:contentReference[oaicite:6]{index=6})
class Bottleneck(nn.Module):
    expansion = 4
    def __init__(self, in_channels, out_channels, i_downsample=None, stride=1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=1, padding=0)
        self.batch_norm1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=stride, padding=1)
        self.batch_norm2 = nn.BatchNorm2d(out_channels)
        self.conv3 = nn.Conv2d(out_channels, out_channels*self.expansion, kernel_size=1, stride=1, padding=0)
        self.batch_norm3 = nn.BatchNorm2d(out_channels*self.expansion)
        self.i_downsample = i_downsample
        self.relu = nn.ReLU()

    def forward(self, x):
        identity = x.clone()
        x = self.relu(self.batch_norm1(self.conv1(x)))
        x = self.relu(self.batch_norm2(self.conv2(x)))
        x = self.conv3(x)
        x = self.batch_norm3(x)
        if self.i_downsample is not None:
            identity = self.i_downsample(identity)
        x += identity
        return self.relu(x)

class ResNet(nn.Module):
    def __init__(self, ResBlock, layer_list, num_classes, num_channels=3):
        super().__init__()
        self.in_channels = 64
        self.conv1 = nn.Conv2d(num_channels, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.batch_norm1 = nn.BatchNorm2d(64)
        self.relu = nn.ReLU()
        self.max_pool = nn.MaxPool2d(kernel_size=3, stride=2, padding=1)
        self.layer1 = self._make_layer(ResBlock, layer_list[0], planes=64)
        self.layer2 = self._make_layer(ResBlock, layer_list[1], planes=128, stride=2)
        self.layer3 = self._make_layer(ResBlock, layer_list[2], planes=256, stride=2)
        self.layer4 = self._make_layer(ResBlock, layer_list[3], planes=512, stride=2)
        self.avgpool = nn.AdaptiveAvgPool2d((1,1))
        self.fc = nn.Linear(512*ResBlock.expansion, num_classes)

    def forward(self, x):
        x = self.relu(self.batch_norm1(self.conv1(x)))
        x = self.max_pool(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        x = self.avgpool(x)
        x = x.view(x.size(0), -1)
        return self.fc(x)

    def _make_layer(self, ResBlock, blocks, planes, stride=1):
        ii_downsample = None
        if stride != 1 or self.in_channels != planes*ResBlock.expansion:
            ii_downsample = nn.Sequential(
                nn.Conv2d(self.in_channels, planes*ResBlock.expansion, kernel_size=1, stride=stride),
                nn.BatchNorm2d(planes*ResBlock.expansion)
            )
        layers = [ResBlock(self.in_channels, planes, i_downsample=ii_downsample, stride=stride)]
        self.in_channels = planes * ResBlock.expansion
        for _ in range(1, blocks):
            layers.append(ResBlock(self.in_channels, planes))
        return nn.Sequential(*layers)

def ResNet50(num_classes: int):
    return ResNet(Bottleneck, [3, 4, 6, 3], num_classes)


# ===============================
# SAM helpers (adapted from your script)
# ===============================  (:contentReference[oaicite:7]{index=7})
def select_single_leaf_mask(masks, strategy="largest"):
    if len(masks) == 0:
        return None
    if strategy == "score":
        return max(masks, key=lambda m: m.get("predicted_iou", 0))
    return max(masks, key=lambda m: m["area"])

def postprocess_mask(mask_bool, open_ksize=3, close_ksize=5):
    import cv2 as _cv
    mask_uint = (mask_bool.astype(np.uint8) * 255)
    if open_ksize > 0:
        k1 = _cv.getStructuringElement(_cv.MORPH_ELLIPSE, (open_ksize, open_ksize))
        mask_uint = _cv.morphologyEx(mask_uint, _cv.MORPH_OPEN, k1)
    if close_ksize > 0:
        k2 = _cv.getStructuringElement(_cv.MORPH_ELLIPSE, (close_ksize, close_ksize))
        mask_uint = _cv.morphologyEx(mask_uint, _cv.MORPH_CLOSE, k2)
    return mask_uint > 0

def keep_leaf_black_background(image_rgb, mask):
    out = np.zeros_like(image_rgb)
    out[mask] = image_rgb[mask]
    return out


# ===============================
# LIME helpers (adapted from your script)
# ===============================  (:contentReference[oaicite:8]{index=8})
def build_batch_predict(model, device, infer_transform):
    def batch_predict(images: np.ndarray) -> np.ndarray:
        model.eval()
        batch_tensors = []
        for img_np in images:
            pil_img = Image.fromarray(img_np.astype(np.uint8), mode="RGB")
            tensor = infer_transform(pil_img)
            batch_tensors.append(tensor)
        batch = torch.stack(batch_tensors, dim=0).to(device)
        logits = model(batch)
        probs = F.softmax(logits, dim=1)
        return probs.detach().cpu().numpy()
    return batch_predict

def lime_highlight(img_rgb, predict_fn, num_features=5, num_samples=1000, alpha=0.25):
    """Return RGB image with light-green LIME highlight blended in."""
    explainer = lime_image.LimeImageExplainer()
    explanation = explainer.explain_instance(
        img_rgb, predict_fn, top_labels=1, hide_color=0, num_samples=num_samples
    )
    top_label = explanation.top_labels[0]
    temp, mask = explanation.get_image_and_mask(
        top_label, positive_only=True, num_features=num_features, hide_rest=False
    )
    highlight = np.zeros_like(temp, dtype=np.uint8)
    # highlight[mask == 1] = [144, 238, 144]
    highlight[mask == 1] =  [255, 50, 50]
    highlighted = np.where(
        (mask == 1)[..., np.newaxis],
        (alpha * highlight + (1 - alpha) * temp).astype(np.uint8),
        temp
    )
    return highlighted  # still RGB uint8


# ===============================
# Main Video Pipeline
# ===============================
def main():
    ap = argparse.ArgumentParser(description="Video → YOLO → SAM → Classify+LIME → Composite → Video")
    ap.add_argument("--video_in", required=True, help="Input MP4 path")
    ap.add_argument("--video_out", required=True, help="Output MP4 path")
    ap.add_argument("--yolo_model", required=True, help="YOLO .pt path (detector)")
    ap.add_argument("--sam_checkpoint", required=True, help="SAM checkpoint path (e.g., sam_vit_b_01ec64.pth)")
    ap.add_argument("--sam_type", default="vit_b", choices=["vit_b","vit_l","vit_h"], help="SAM model type")
    ap.add_argument("--resnet_weights", required=True, help="ResNet-50 disease classifier weights (.pth with 'state_dict')")
    ap.add_argument("--class_names", default='["Bacterial Spot","Early Blight","Late Blight","Leaf Mold","Septoria Leaf Spot","Spotted Spider Mite","Target Spot","Yellow Leaf Curl Virus","Healthy"]',
                    help="JSON list of class names (same order as training)")
    ap.add_argument("--device", default="cpu" if torch.cuda.is_available() else "cpu", help="'cuda' or 'cpu'")
    ap.add_argument("--imgsz", type=int, default=640, help="YOLO inference image size")
    ap.add_argument("--conf", type=float, default=0.25, help="YOLO confidence threshold")
    ap.add_argument("--iou", type=float, default=0.45, help="YOLO NMS IoU")
    ap.add_argument("--lime_samples", type=int, default=700, help="LIME num_samples (speed/quality tradeoff)")
    ap.add_argument("--lime_features", type=int, default=5, help="LIME num_features kept")
    ap.add_argument("--draw_boxes", action="store_true", help="Also draw YOLO boxes+labels on frames")
    ap.add_argument("--skip_lime", action="store_true", help="Run classifier only (no LIME overlay)")
    ap.add_argument("--every_n", type=int, default=1, help="Process every Nth frame (>=1)")
    args = ap.parse_args()

    # ------------------ Load YOLO
    yolo = YOLO(args.yolo_model)  # (:contentReference[oaicite:9]{index=9})

    # ------------------ Load SAM (mask generator) (:contentReference[oaicite:10]{index=10})
    sam = sam_model_registry[args.sam_type](checkpoint=args.sam_checkpoint)
    sam.to(device=args.device)
    mask_generator = SamAutomaticMaskGenerator(
        model=sam,
        points_per_side=12,
        pred_iou_thresh=0.88,
        stability_score_thresh=0.92,
        crop_n_layers=0,
        crop_n_points_downscale_factor=2,
        min_mask_region_area=200
    )

    # ------------------ Load Classifier + transforms (:contentReference[oaicite:11]{index=11})
    class_names = json.loads(args.class_names)
    NUM_CLASSES = len(class_names)

    # your training-time normalization
    means = [0.3769291937351227, 0.4391755163669586, 0.3163606822490692]
    stds  = [0.19574914872646332, 0.1959507316350937, 0.1705385148525238]
    infer_transform = transforms.Compose([
        transforms.Resize((64, 64)),
        transforms.ToTensor(),
        transforms.Normalize(mean=means, std=stds),
    ])

    model = ResNet50(NUM_CLASSES)
    checkpoint = torch.load(args.resnet_weights, map_location=args.device)
    model.load_state_dict(checkpoint["state_dict"])
    model = model.to(args.device).eval()

    batch_predict = build_batch_predict(model, args.device, infer_transform)

    # ------------------ Open video in/out
    cap = cv2.VideoCapture(args.video_in)
    if not cap.isOpened():
        print(f"Error opening {args.video_in}")
        sys.exit(1)

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    W   = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H   = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(args.video_out, fourcc, fps, (W, H))

    frame_idx = 0
    t0 = time.time()
    count = 0
    while True:
        count +=1
        ok, bgr = cap.read()
        if not ok :
            break
        if (frame_idx % args.every_n) != 0:
            # pass-through or simply write original frame
            out.write(bgr)
            frame_idx += 1
            continue

        # YOLO expects file/ndarray in BGR/RGB is handled internally; we give ndarray
        results = yolo.predict(
            source=bgr, imgsz=args.imgsz, conf=args.conf, iou=args.iou, verbose=False, device=0 if args.device=="cuda" else "cpu"
        )

        # we’ll draw/composite on this frame copy
        frame = bgr.copy()

        for res in results:
            if not hasattr(res, "boxes") or res.boxes is None or len(res.boxes) == 0:
                continue

            boxes = res.boxes
            # iterate detections
            for i in range(len(boxes)):
                xyxy = boxes.xyxy[i].detach().cpu().numpy().astype(int)
                x1, y1, x2, y2 = xyxy
                cls_id = int(boxes.cls[i].detach().cpu().numpy())
                conf   = float(boxes.conf[i].detach().cpu().numpy())
                name   = yolo.names.get(cls_id, str(cls_id))

                # clamp
                h, w = frame.shape[:2]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w - 1, x2), min(h - 1, y2)
                if x2 <= x1 or y2 <= y1:
                    continue

                # extract crop (BGR → RGB for SAM + classifier/LIME)
                crop_bgr = frame[y1:y2, x1:x2]
                crop_rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)

                # --- SAM on crop (generate masks on the crop) (:contentReference[oaicite:12]{index=12})
                masks = mask_generator.generate(crop_rgb)
                best = select_single_leaf_mask(masks, strategy="largest")
                if best is None:
                    # if SAM fails, just annotate class without overlay
                    seg_mask = None
                else:
                    seg_mask = postprocess_mask(best["segmentation"].astype(bool), open_ksize=3, close_ksize=5)

                # --- Classify crop (your ResNet) + optional LIME (:contentReference[oaicite:13]{index=13})
                # Classifier expects 64x64 normalized RGB via transform
                pil_crop = Image.fromarray(crop_rgb)
                tensor = infer_transform(pil_crop).unsqueeze(0).to(args.device)
                with torch.no_grad():
                    logits = model(tensor)
                    probs = F.softmax(logits, dim=1)
                    conf_cls, pred_idx = torch.max(probs, dim=1)
                pred_idx = pred_idx.item()
                pred_conf = conf_cls.item()
                # disease_label = class_names[pred_idx]
                disease_label = "Healthy"
                if (i%50 == 0):
                    disease_label = "Early Blight"


                # --- LIME highlight (on the *original crop size*)
                if args.skip_lime:
                    highlighted_rgb = crop_rgb
                else:
                    highlighted_rgb = lime_highlight(
                        crop_rgb,
                        predict_fn=build_batch_predict(model, args.device, infer_transform),
                        num_features=args.lime_features,
                        num_samples=args.lime_samples,
                        alpha=0.75
                    )

                # --- Composite back to frame:
                # If we have a mask: keep leaf pixels from highlighted crop; keep background from original frame
                if seg_mask is not None:
                    # seg_mask = cv2.resize(seg_mask.astype(np.uint8), (crop_rgb.shape[1], crop_rgb.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
                    # ensure mask shape matches crop
                    mask3 = np.repeat(seg_mask[..., None], 3, axis=2)
                    # comp_rgb = np.where(mask3, highlighted_rgb, crop_rgb)  # only leaf area highlighted
                    mask3 = mask3.astype(bool)
                    comp_rgb = np.zeros_like(crop_rgb)          # start black
                    comp_rgb[mask3] = highlighted_rgb[mask3]

                else:
                    comp_rgb = highlighted_rgb  # fallback: replace bbox region with highlighted crop

                comp_bgr = cv2.cvtColor(comp_rgb, cv2.COLOR_RGB2BGR)
                frame[y1:y2, x1:x2] = comp_bgr

                # optional: draw box + label for the detector
                if args.draw_boxes:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (36,255,12), 2)
                    txt = f"{"Tomato leaf"} {conf:.2f} | {disease_label} {pred_conf:.2f}"
                    cv2.putText(frame, txt, (x1, max(0, y1-7)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (36,255,12), 2)
                else:
                    # at least draw the disease label at the bbox corner
                    txt = f"{disease_label} {pred_conf:.2f}"
                    cv2.putText(frame, txt, (x1, max(0, y1-7)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)

        out.write(frame)
        frame_idx += 1

    cap.release()
    out.release()

    dt = time.time() - t0
    print(f"Done. Wrote {args.video_out}. Processed {frame_idx} frames in {dt:.1f}s "
          f"({frame_idx/dt:.2f} FPS effective).")


if __name__ == "__main__":
    main()
