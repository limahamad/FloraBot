# -*- coding: utf-8 -*-



from flask import Flask, request, jsonify
import cv2
import numpy as np
import os
import json
import time
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore, storage

app = Flask(__name__)

# Firebase setup
SERVICE_ACCOUNT_KEY_PATH = "florabot-e043a-firebase-adminsdk-fbsvc-ff87bcb109.json"
cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
firebase_admin.initialize_app(cred, {
    'storageBucket': 'florabot-e043a.firebasestorage.app'  # Standard format for Firebase Storage
})

# Initialize Firestore and Storage
db = firestore.client()
bucket = storage.bucket()

# Directory for storing data locally
DATA_DIR = "robot_data"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "images"), exist_ok=True)

# Endpoint to receive images
@app.route('/upload/image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image provided"}), 400
        
        # Get user ID if provided
        user_id = request.form.get('userId', 'default_user')
        
        file = request.files['image']
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"image_{timestamp}.jpg"
        filepath = os.path.join(DATA_DIR, "images", filename)
        
        # Save original image locally
        file.save(filepath)
        
        # Process image
        img = cv2.imread(filepath)
        results = process_image(img)
        
        try:
            # Upload original image to Firebase Storage
            blob = bucket.blob(f"images/{user_id}/{filename}")
            blob.upload_from_filename(filepath)
            
            # Get public URL
            blob.make_public()
            image_url = blob.public_url
            
            # Create NDVI and disease detection versions
            ndvi_filename = f"ndvi_{timestamp}.jpg"
            disease_filename = f"disease_{timestamp}.jpg"
            
            # Save NDVI and disease images locally (placeholders)
            cv2.imwrite(os.path.join(DATA_DIR, "images", ndvi_filename), img)
            cv2.imwrite(os.path.join(DATA_DIR, "images", disease_filename), img)
            
            # Upload NDVI and disease images to Firebase Storage
            ndvi_blob = bucket.blob(f"images/{user_id}/{ndvi_filename}")
            ndvi_blob.upload_from_filename(os.path.join(DATA_DIR, "images", ndvi_filename))
            ndvi_blob.make_public()
            ndvi_url = ndvi_blob.public_url
            
            disease_blob = bucket.blob(f"images/{user_id}/{disease_filename}")
            disease_blob.upload_from_filename(os.path.join(DATA_DIR, "images", disease_filename))
            disease_blob.make_public()
            disease_url = disease_blob.public_url
            
            # Store metadata in Firestore matching your example structure
            image_data = {
                "title": f"Plant {timestamp}",  # Default title
                "description": "The image is a close-up of a plant stem. The stem is long and slender, with a greenish-brown color. The leaves of the plant are a mix of green and white, with some areas appearing darker and others lighter. The veins of the leaves are visible, and they are arranged in a vertical pattern. The texture of the skin appears to be rough and uneven. The image is framed by a thin green border.'}",
                "image": image_url,
                "image_ndvi": ndvi_url,
                "image_disease": disease_url,
                "ssg": "",
                "PLD": "Predicted Disease: Gray Leaf Spot",
                "alert": True,  # Added this field to match your example
                # You can removea or comment out fields that don't match your example
                # "timestamp": timestamp,
                # "detection_results": results
            }
            
            # Add to user's plants collection
            user_ref = db.collection('plants').document(user_id)
            
            # Check if user document exists
            doc = user_ref.get()
            if doc.exists:
                # Update existing plants array
                user_ref.update({
                    "plants": firestore.ArrayUnion([image_data])
                })
            else:
                # Create new document with plants array
                user_ref.set({
                    "userId": user_id,
                    "plants": [image_data]
                })
            
            return jsonify({"status": "success", "data": image_data})
            
        except Exception as storage_error:
            # If Firebase Storage fails, return error with details
            print(f"Storage error: {str(storage_error)}")
            return jsonify({
                "status": "error", 
                "message": "Failed to upload to Firebase Storage",
                "error": str(storage_error)
            }), 500
            
    except Exception as e:
        # General error handling
        print(f"Error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

# Endpoint to receive sensor data
@app.route('/upload/sensor', methods=['POST'])
def upload_sensor():
    try:
        sensor_data = request.json
        if not sensor_data:
            return jsonify({"error": "No sensor data provided"}), 400
        
        # Get user ID if provided
        user_id = sensor_data.get('userId', 'default_user')
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sensor_data["timestamp"] = timestamp
        
        # Process sensor data
        processed_sensor_data = process_sensor_data(sensor_data)
        
        # Store in Firestore
        sensor_ref = db.collection('sensors').document(user_id)
        doc = sensor_ref.get()
        if doc.exists:
            sensor_ref.update({
                "data": firestore.ArrayUnion([processed_sensor_data])
            })
        else:
            sensor_ref.set({
                "userId": user_id,
                "data": [processed_sensor_data]
            })
        
        return jsonify({"status": "success", "data": processed_sensor_data})
    
    except Exception as e:
        print(f"Sensor upload error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

# Endpoint to receive messages
@app.route('/upload/message', methods=['POST'])
def upload_message():
    try:
        message_data = request.json
        if not message_data or "message" not in message_data:
            return jsonify({"error": "No message provided"}), 400
        
        # Get user ID if provided
        user_id = message_data.get('userId', 'default_user')
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        message_data["timestamp"] = timestamp
        
        # Store in Firestore
        message_ref = db.collection('messages').document(user_id)
        doc = message_ref.get()
        if doc.exists:
            message_ref.update({
                "messages": firestore.ArrayUnion([message_data])
            })
        else:
            message_ref.set({
                "userId": user_id,
                "messages": [message_data]
            })
        
        return jsonify({"status": "success", "data": message_data})
    
    except Exception as e:
        print(f"Message upload error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

# Endpoint for getting all data (now redirects to Firebase)
@app.route('/data', methods=['GET'])
def get_data():
    return jsonify({
        "message": "Data is now stored in Firebase. Use your mobile app to fetch it directly."
    })

# Endpoint to get specific data type (now redirects to Firebase)
@app.route('/data/<data_type>', methods=['GET'])
def get_data_by_type(data_type):
    return jsonify({
        "message": f"{data_type} data is now stored in Firebase. Use your mobile app to fetch it directly."
    })

# Image processing function
def process_image(image):
    # Example: Simple object detection using edges
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    results = []
    for contour in contours:
        if cv2.contourArea(contour) > 500:  # Filter small contours
            x, y, w, h = cv2.boundingRect(contour)
            results.append({
                "type": "object",
                "confidence": 0.8,
                "bbox": [x, y, w, h]
            })
    
    return results

# Sensor data processing function
def process_sensor_data(data):
    # Example processing
    if "temperature" in data:
        data["temperature_calibrated"] = data["temperature"] * 1.02
    
    if "accelerometer" in data:
        accel = data["accelerometer"]
        data["motion_intensity"] = (accel["x"]**2 + accel["y"]**2 + accel["z"]**2)**0.5
    
    return data

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)