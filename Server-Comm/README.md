# Server Communication

Upload images and sensor data from FloraBot to Firebase Cloud Storage.

## Setup

1. **Install dependencies**
```bash
pip install flask firebase-admin opencv-python requests
```

2. **Add Firebase credentials**
   - Place your Firebase service account JSON file in this folder
   - Update the filename in `robot_server.py` if different

## Usage

### 1. Start the Server

```bash
python robot_server.py
```

Server runs on `http://localhost:5000`

### 2. Send Images

```python
from send_image import send_image

# Upload an image
# Use localhost if running on same machine, or server's IP if on network
send_image(
    server_url="http://localhost:5000",  # or "http://192.168.1.X:5000" for network
    image_path="path/to/image.jpg",
    user_id="your_firebase_user_id"
)
```

### 3. Send Sensor Data

```python
from send_sensor import send_sensor_data

# Send sensor readings
sensor_data = {
    "temperature": 25.5,
    "accelerometer": {"x": 9.1, "y": 10, "z": 9.8}
}

send_sensor_data(
    server_url="http://localhost:5000",  # or "http://192.168.1.X:5000" for network
    sensor_data=sensor_data,
    user_id="your_firebase_user_id"
)
```

## API Endpoints

- `POST /upload/image` - Upload robot camera images
- `POST /upload/sensor` - Upload sensor readings

## Files

- **robot_server.py** - Flask server that receives and stores data to Firebase
- **send_image.py** - Client script to upload images
- **send_sensor.py** - Client script to upload sensor data
- **florabot-*.json** - Firebase admin credentials (keep private!)
