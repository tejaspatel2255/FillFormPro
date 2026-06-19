import os
import sys
import zipfile
import shutil
import requests
from tqdm import tqdm

# Available English models
MODELS = {
    "1": {
        "name": "Small Model (Fast, 39 MB)",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "zip_name": "vosk-model-small-en-us-0.15.zip",
        "folder_name": "vosk-model-small-en-us-0.15",
        "target_folder": "vosk_model_small"
    },
    "2": {
        "name": "Medium Model (Recommended, High Accuracy, 128 MB)",
        "url": "https://alphacephei.com/vosk/models/vosk-model-en-us-0.22-lgraph.zip",
        "zip_name": "vosk-model-en-us-0.22-lgraph.zip",
        "folder_name": "vosk-model-en-us-0.22-lgraph",
        "target_folder": "vosk_model_medium"
    },
    "3": {
        "name": "Large Model (Maximum Accuracy, 1.8 GB)",
        "url": "https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip",
        "zip_name": "vosk-model-en-us-0.22.zip",
        "folder_name": "vosk-model-en-us-0.22",
        "target_folder": "vosk_model_large"
    }
}

# Determine destination directory
DEST_DIR = "data/models"
if not os.path.exists(DEST_DIR):
    DEST_DIR = "models"
    os.makedirs(DEST_DIR, exist_ok=True)

def select_model():
    print("\nSelect Vosk English Model to install:")
    for key, info in MODELS.items():
        print(f"  [{key}] {info['name']}")
    
    choice = input("\nEnter your choice (1, 2, or 3) [Default: 2]: ").strip()
    if not choice:
        choice = "2"
        
    if choice not in MODELS:
        print("[ERROR] Invalid choice. Exiting.")
        sys.exit(1)
        
    return MODELS[choice]

def download_model(model_info):
    url = model_info["url"]
    zip_path = os.path.join(DEST_DIR, model_info["zip_name"])
    final_model_path = os.path.join(DEST_DIR, model_info["target_folder"])

    print(f"\n[INFO] Downloading offline Vosk language model...")
    print(f"[INFO] Model: {model_info['name']}")
    print(f"[INFO] Source: {url}")
    print(f"[INFO] Destination: {zip_path}\n")

    # Request stream
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    # Download progress bar
    with open(zip_path, "wb") as f, tqdm(
        desc="Downloading model zip",
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for data in response.iter_content(chunk_size=8192):
            f.write(data)
            bar.update(len(data))
            
    print("\n[INFO] Download complete. Extracting model...")
    
    # Extract zip
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(DEST_DIR)
        
    # Rename folder to target folder name
    extracted_folder = os.path.join(DEST_DIR, model_info["folder_name"])
    if os.path.exists(extracted_folder):
        if os.path.exists(final_model_path):
            shutil.rmtree(final_model_path)
        os.rename(extracted_folder, final_model_path)
        print(f"\n[SUCCESS] Offline language model set up at: {final_model_path}")
    else:
        print(f"[ERROR] Extracted folder '{extracted_folder}' not found.")
        sys.exit(1)
        
    # Clean up zip
    if os.path.exists(zip_path):
        os.remove(zip_path)
        print("[INFO] Temporary zip file cleaned up.")

if __name__ == "__main__":
    try:
        selected = select_model()
        download_model(selected)
    except KeyboardInterrupt:
        print("\n[WARN] Download cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Failed to install model: {e}")
        sys.exit(1)
