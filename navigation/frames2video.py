import cv2
import os
from natsort import natsorted

# === CONFIGURATION ===
frames_folder = 'frames'  # Folder containing frame images
output_video_path = 'reconstructed_video.mp4'
fps = 30  # Set the desired FPS for output video

# === STEP 1: Load frame file names and sort naturally ===
frame_files = [f for f in os.listdir(frames_folder) if f.endswith(('.png', '.jpg'))]
frame_files = natsorted(frame_files)  # e.g., frame_1.png, frame_2.png, ...

# === STEP 2: Get frame size from the first frame ===
first_frame = cv2.imread(os.path.join(frames_folder, frame_files[0]))
height, width, _ = first_frame.shape

# === STEP 3: Initialize video writer ===
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

# === STEP 4: Write each frame to the video ===
for file in frame_files:
    frame = cv2.imread(os.path.join(frames_folder, file))
    out.write(frame)

out.release()
print(f"Video saved to: {output_video_path}")
