import sys
import numpy as np
import tensorflow as tf
from PIL import Image
import cv2

def load_model(path="moon_mineral_model.h5"):
    print(f"Loading model from {path}...")
    model = tf.keras.models.load_model(path, custom_objects={'mse': tf.keras.losses.MeanSquaredError()})
    print("Model loaded.")
    print("Model output shape:", model.output_shape)
    return model

def preprocess_image(img):
    img = cv2.resize(img, (256, 256))
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=(0, -1))  # batch + channel dims
    return img

def load_image_from_path(C:\Users\gauri\OneDrive\Desktop\crater 3\craters.jpg):
    print(f"Loading image from path: {path}")
    img = Image.open(path).convert("L")  # grayscale
    img = np.array(img)
    print(f"Image loaded. Shape: {img.shape}")
    return img

def predict_minerals(model, img):
    processed = preprocess_image(img)
    preds = model.predict(processed)
    feo = float(preds[0][0])  # single output assumed
    tio2 = None  # no prediction for TiO2 available
    return feo, tio2

def check_safety(feo, tio2=None):
    if tio2 is None:
        # Use FeO only for decision
        if feo < 10:
            return "Safe to land (Highland terrain)"
        else:
            return "Risky landing (Mare basalt region)"
    else:
        if feo < 10 and tio2 < 4:
            return "Safe to land (Highland terrain)"
        else:
            return "Risky landing (Mare basalt region)"

def main(input_path):
    model = load_model()
    img = load_image_from_path(input_path)
    feo, tio2 = predict_minerals(model, img)
    print(f"FeO %: {feo:.2f}")
    if tio2 is not None:
        print(f"TiO2 %: {tio2:.2f}")
    print("Landing safety:", check_safety(feo, tio2))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <image_path>")
    else:
        main(sys.argv[1])
