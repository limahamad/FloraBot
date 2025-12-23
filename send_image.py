import requests
import os
import sys
from pathlib import Path

def send_image(server_url, image_path, user_id="default_user"):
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

            response = requests.post(
                f"{server_url}/upload/image",
                files=files,
                data=data,
                timeout=30
            )

            print(f"Response status code: {response.status_code}")
            print(f"Response content: {response.text[:200]}...")

            try:
                return response.json()
            except requests.exceptions.JSONDecodeError:
                print("Error: Server did not return valid JSON")
                return {"error": "Invalid server response"}

    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to server at {server_url}")
        return {"error": "Connection error"}
    except requests.exceptions.Timeout:
        print("Error: Request timed out after 30 seconds")
        return {"error": "Request timeout"}
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return {"error": str(e)}


# ==========================
# Command-line interface
# ==========================
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python send_image.py <image_path> [user_id] [server_url]")
        print("Example:")
        print("  python send_image.py data/sample_images/corn_leaf.png user123 http://127.0.0.1:5000")
        sys.exit(1)

    image_path = Path(sys.argv[1])

    user_id = sys.argv[2] if len(sys.argv) > 2 else "default_user"
    server_url = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:5000"

    result = send_image(server_url, str(image_path), user_id)

    if result:
        print("\nResult:")
        print(result)
