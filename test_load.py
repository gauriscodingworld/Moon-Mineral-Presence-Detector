from PIL import Image
import numpy as np

def load_image_from_path(path):
    try:
        img = Image.open(path).convert("L")  # grayscale
        img = np.array(img)
        return img
    except Exception as e:
        print(f"Error loading image: {e}")
        return None

img = load_image_from_path("https://upload.wikimedia.org/wikipedia/commons/9/9f/Moon-craters.jpg")
print(img.shape if img is not None else "Failed to load")
