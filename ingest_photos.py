import os
import requests
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS

# Configuration
GORSE_API_URL = "http://localhost:8088/api/item"
PHOTOS_DIR = "./photos"  # Change this to your photos folder path

def get_photo_metadata(file_path):
    """Extracts basic EXIF data and metadata from an image."""
    try:
        with Image.open(file_path) as img:
            metadata = {
                "ItemId": os.path.basename(file_path),
                "IsHidden": False,
                "Categories": ["photos"],
                "Timestamp": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat() + "Z",
                "Labels": [],
                "Comment": f"Local photo: {os.path.basename(file_path)}"
            }
            
            # Extract EXIF data if it exists
            exif_data = img._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)
                    
                    # Grab the original creation date if available
                    if tag == "DateTimeOriginal" and isinstance(value, str):
                        try:
                            # Convert EXIF date format (YYYY:MM:DD HH:MM:SS) to ISO format
                            dt = datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
                            metadata["Timestamp"] = dt.isoformat() + "Z"
                        except ValueError:
                            pass
                    
                    # Use camera model or software as automatic contextual labels
                    if tag in ["Make", "Model"] and isinstance(value, str):
                        label = value.strip().replace(" ", "_").lower()
                        if label not in metadata["Labels"]:
                            metadata["Labels"].append(label)
            
            # Deduce a basic label from the extension (e.g., png, jpg)
            ext = os.path.splitext(file_path)[1].lower().replace('.', '')
            metadata["Labels"].append(ext)
            
            return metadata
    except Exception as e:
        print(f"Skipping {file_path}: Error processing image: {e}")
        return None

def upload_to_gorse(item_data):
    """Sends the structured metadata to the local Gorse instance."""
    try:
        response = requests.post(GORSE_API_URL, json=item_data)
        if response.status_code == 200:
            print(f"Successfully indexed: {item_data['ItemId']}")
        else:
            print(f"Failed to index {item_data['ItemId']}: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to Gorse. Is your docker container running?")

def main():
    if not os.path.exists(PHOTOS_DIR):
        print(f"Error: Directory '{PHOTOS_DIR}' does not exist.")
        return

    print(f"Scanning directory: {PHOTOS_DIR} ...")
    supported_extensions = ('.jpg', '.jpeg', '.png', '.webp')
    
    count = 0
    for root, _, files in os.walk(PHOTOS_DIR):
        for file in files:
            if file.lower().endswith(supported_extensions):
                file_path = os.path.join(root, file)
                photo_metadata = get_photo_metadata(file_path)
                if photo_metadata:
                    upload_to_gorse(photo_metadata)
                    count += 1
                    
    print(f"\nFinished! Attempted to index {count} photos.")

if __name__ == "__main__":
    main()