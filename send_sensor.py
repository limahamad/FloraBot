import requests
import json

def send_sensor_data(server_url, sensor_data, user_id="default_user"):
    headers = {'Content-Type': 'application/json'}
    
    # Add user ID to sensor data
    sensor_data["userId"] = user_id
    
    response = requests.post(
        f"{server_url}/upload/sensor",
        data=json.dumps(sensor_data),
        headers=headers
    )
    return response.json()

# Example usage
temperature = 25.5
accelerometer = {"x": 9.1, "y": 10, "z": 9.8}
sensor_data = {
    "temperature": temperature,
    "accelerometer": accelerometer
}

user_id = "MA3VM5KTL6OXsum7GIlwbvelHf43"  # Get this from Firebase Auth
result = send_sensor_data("http://192.168.1.16:5000", sensor_data, user_id)
print(result)
