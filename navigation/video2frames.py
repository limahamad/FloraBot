import cv2
import os


# === CONFIGURATION ===
video_path = 'video.MOV'    # Input video path
output_folder = 'frames'          # Folder to save frames

# === STEP 1: Read video and extract frames ===
cap = cv2.VideoCapture(video_path)
fps = int(cap.get(cv2.CAP_PROP_FPS))
width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

os.makedirs(output_folder, exist_ok=True)

frame_list = []
frame_idx = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame_path = os.path.join(output_folder, f'frame_{frame_idx:04d}.jpg')
    cv2.imwrite(frame_path, frame)
    frame_list.append(frame)
    frame_idx += 1

cap.release()
print(f"Extracted {len(frame_list)} frames.")

