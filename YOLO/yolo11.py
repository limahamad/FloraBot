import ultralytics
import cv2
import os
from pathlib import Path
from ultralytics import YOLO

ultralytics.checks()
cnt = 0
PROJECT_ROOT = Path(__file__).resolve().parent

MODEL_PATH = PROJECT_ROOT / "models/best.pt"
INPUT_IMAGE = PROJECT_ROOT / "data/train/Tomato_Bacterial_spot/Tomato_leaf_bacterial_spot_92.jpg"
OUTPUT_DIR = PROJECT_ROOT / "outputs/yoloLeafDet/crops"
OUTPUT_IMG_DIR = PROJECT_ROOT / "outputs/yoloLeafDet"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_IMG_DIR.mkdir(parents=True, exist_ok=True)

model = YOLO(str(MODEL_PATH))
model.to("cpu")

frame = cv2.imread(str(INPUT_IMAGE))
results = model(str(INPUT_IMAGE))

for result in results:
    boxes = result.boxes
    for i in range(len(boxes)):
        xyxy = boxes.xyxy[i].cpu().numpy().astype(int)
        cls_id = int(boxes.cls[i].cpu().numpy())
        conf = float(boxes.conf[i].cpu().numpy())
        class_name = model.names[cls_id]

        x1, y1, x2, y2 = xyxy

        frame = cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        frame = cv2.putText(
            frame,
            f"{class_name} {conf:.2f}",
            (x1, y1 - 7),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (36, 255, 12),
            1
        )

        crop = frame[y1:y2, x1:x2]
        crop_filename = OUTPUT_DIR / f"image_{cnt+6}_{i}.png"
        cv2.imwrite(str(crop_filename), crop)

cv2.imwrite(str(OUTPUT_IMG_DIR / f"img{cnt+6}.png"), frame)
cnt += 1
