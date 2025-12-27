import requests
import os
import sys

def send_image(server_url, image_path, user_id="default_user"):
    # Check if the image file exists
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found")
        return None
    
    print(f"Sending image: {image_path}")
    print(f"To server: {server_url}")
    print(f"For user: {user_id}")
    
    try:
        with open(image_path, 'rb') as img:
            files = {'image': img}
            data = {'userId': user_id}
            
            # Print request details
            print(f"Sending POST request to {server_url}/upload/image")
            
            # Make the request with a timeout
            response = requests.post(
                f"{server_url}/upload/image", 
                files=files, 
                data=data,
                timeout=30  # Add a timeout
            )
            
            # Print response details
            print(f"Response status code: {response.status_code}")
            print(f"Response content: {response.text[:200]}...")  # Print first 200 chars
            
            # Check if the response is valid JSON
            try:
                return response.json()
            except requests.exceptions.JSONDecodeError:
                print("Error: Server did not return valid JSON")
                print(f"Full response: {response.text}")
                return {"error": "Invalid server response"}
                
    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to server at {server_url}")
        return {"error": "Connection error"}
    except requests.exceptions.Timeout:
        print(f"Error: Request timed out after 30 seconds")
        return {"error": "Request timeout"}
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return {"error": str(e)}

# Example usage
if __name__ == "__main__":
    # Server URL - make sure this is your correct server address
    server_url = "http://127.0.0.1:5000"  # Change to your actual server IP
    
    # User ID - Replace with your Firebase user ID
    user_id = "F2o3ZIxUyuPLJ6jfObRF"  # Use a valid Firebase user ID
    
    # Image path - Make sure this is the correct path to your image
    image_path = "TomatoPhoto.jpeg"  # Make sure this file exists
    
    # Check command-line arguments
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    if len(sys.argv) > 2:
        user_id = sys.argv[2]
    if len(sys.argv) > 3:
        server_url = sys.argv[3]
    
    # Send the image
    result = send_image(server_url, image_path, user_id)
    
    # Print the result
    if result:
        print("\nResult:")
        print(result)