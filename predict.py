import numpy as np
import tensorflow as tf
import rasterio
import os

# Load the trained model
print("Loading trained model...")
try:
    model = tf.keras.models.load_model("moon_mineral_model.h5", compile=False)
    # Recompile if needed (without metrics to avoid deserialization issues)
    model.compile(optimizer="adam", loss="mse")
    print("Model loaded successfully!\n")
except Exception as e:
    print(f"Error loading model: {e}")
    print("Trying alternative loading method...")
    import h5py
    model = tf.keras.models.load_model("moon_mineral_model.h5")
    print("Model loaded successfully!\n")

def predict_from_patch(img_patch):
    """Predict FeO and TiO2 from a 256x256 image patch"""
    # Normalize the patch
    img = img_patch.astype("float32")
    if img.max() > 0:
        img = img / img.max()
    else:
        print("Warning: Patch contains only zeros")
        return None, None
    
    # Reshape for model input: (1, 256, 256, 1)
    img = np.expand_dims(img, axis=(0, -1))
    
    # Make prediction
    predictions = model.predict(img, verbose=0)
    feo_pred = float(predictions[0][0][0])
    tio2_pred = float(predictions[1][0][0])
    
    return feo_pred, tio2_pred

def predict_from_moon_image(img_path, center_lat=0, center_lon=0, patch_size=256):
    """Extract a patch from moon image and predict minerals"""
    print(f"Loading moon image from: {img_path}")
    
    with rasterio.open(img_path) as src:
        # Get image dimensions
        height, width = src.height, src.width
        print(f"Image dimensions: {height} x {width}")
        
        # Calculate center coordinates (simple approach - use center of image)
        # For a more sophisticated approach, you could convert lat/lon to pixel coordinates
        center_y = height // 2
        center_x = width // 2
        
        # Extract a 256x256 patch from center
        y_start = max(0, center_y - patch_size // 2)
        x_start = max(0, center_x - patch_size // 2)
        y_end = min(height, y_start + patch_size)
        x_end = min(width, x_start + patch_size)
        
        # Read the patch
        window = rasterio.windows.Window(x_start, y_start, x_end - x_start, y_end - y_start)
        patch = src.read(1, window=window)
        
        # If patch is smaller than 256x256, pad it
        if patch.shape[0] < patch_size or patch.shape[1] < patch_size:
            padded = np.zeros((patch_size, patch_size), dtype=patch.dtype)
            padded[:patch.shape[0], :patch.shape[1]] = patch
            patch = padded
        
        # Handle nodata values
        if src.nodata is not None:
            patch = np.where(patch == src.nodata, 0, patch)
        
        print(f"Extracted patch from coordinates: ({y_start}, {x_start}) to ({y_end}, {x_end})")
        print(f"Patch shape: {patch.shape}\n")
        
        # Make prediction
        feo, tio2 = predict_from_patch(patch)
        
        return feo, tio2

def analyze_mineral_presence(feo, tio2):
    """Analyze and report mineral presence"""
    # Ensure non-negative values (model might predict slightly negative due to training)
    feo = max(0, feo)
    tio2 = max(0, tio2)
    
    print("=" * 60)
    print("MINERAL PRESENCE ANALYSIS")
    print("=" * 60)
    print(f"\nFeO (Iron Oxide) Content: {feo:.6f}%")
    print(f"TiO2 (Titanium Dioxide) Content: {tio2:.6f}%")
    print()
    
    # Interpret results based on typical lunar values
    # Note: Model outputs are normalized, so these are relative predictions
    print("Interpretation:")
    if feo < 0.0001:
        print("  - FeO: Very low (typical of highland regions)")
    elif feo < 0.001:
        print("  - FeO: Low (highland/mixed terrain)")
    elif feo < 0.01:
        print("  - FeO: Moderate (mare basalt regions)")
    else:
        print("  - FeO: High (mare basalt regions)")
    
    if tio2 < 0.0001:
        print("  - TiO2: Very low (typical of highland regions)")
    elif tio2 < 0.0004:
        print("  - TiO2: Low (highland/mixed terrain)")
    elif tio2 < 0.004:
        print("  - TiO2: Moderate (mare basalt regions)")
    else:
        print("  - TiO2: High (mare basalt regions)")
    
    print()
    print("Terrain Classification:")
    if feo < 0.0001 and tio2 < 0.0001:
        print("  -> Highland Terrain (anorthositic, low FeO/TiO2)")
        print("  -> Landing Safety: SAFE (stable, low volcanic activity)")
        print("  -> Characteristics: Ancient crust, low iron/titanium content")
    elif feo > 0.001 or tio2 > 0.0004:
        print("  -> Mare Basalt Region (high FeO/TiO2)")
        print("  -> Landing Safety: MODERATE (volcanic origin, may have variations)")
        print("  -> Characteristics: Volcanic flows, higher mineral content")
    else:
        print("  -> Mixed/Transitional Terrain")
        print("  -> Landing Safety: MODERATE")
        print("  -> Characteristics: Combination of highland and mare features")
    
    print("=" * 60)

def predict_from_patch_file(patch_path):
    """Predict from a saved patch file"""
    print(f"Loading patch from: {patch_path}")
    patch = np.load(patch_path)
    print(f"Patch shape: {patch.shape}\n")
    
    feo, tio2 = predict_from_patch(patch)
    return feo, tio2

if __name__ == "__main__":
    import glob
    
    # Try to use an existing patch first (more reliable)
    patch_files = sorted(glob.glob("data/patches/img_*.npy"))
    
    if len(patch_files) > 0:
        # Test multiple patches to show variety
        import random
        test_patches = random.sample(patch_files, min(3, len(patch_files)))
        
        print(f"Analyzing {len(test_patches)} moon image patches...\n")
        
        for i, selected_patch in enumerate(test_patches, 1):
            patch_num = selected_patch.split("_")[-1].split(".")[0]
            print(f"\n{'='*60}")
            print(f"PATCH {i}/{len(test_patches)} - Patch #{patch_num}")
            print(f"{'='*60}\n")
            
            try:
                feo, tio2 = predict_from_patch_file(selected_patch)
                
                if feo is not None and tio2 is not None:
                    analyze_mineral_presence(feo, tio2)
                else:
                    print("Error: Could not make prediction")
            except Exception as e:
                print(f"Error during prediction: {e}")
                import traceback
                traceback.print_exc()
        
        print(f"\n{'='*60}")
        print("ANALYSIS COMPLETE")
        print(f"{'='*60}")
        print(f"\nAnalyzed {len(test_patches)} patches from the Moon Clementine dataset.")
        print("Note: Predictions are based on the trained model using FeO data.")
        print("TiO2 predictions may be less accurate as placeholder data was used during training.")
    else:
        # Fallback: try to use the moon image directly
        moon_img_path = "data/moon_img.tif"
        
        if not os.path.exists(moon_img_path):
            print(f"Error: No patches or moon image found.")
            print("Please run preprocess.py first to create patches.")
        else:
            try:
                # Extract a patch from the center of the moon image and predict
                feo, tio2 = predict_from_moon_image(moon_img_path)
                
                if feo is not None and tio2 is not None:
                    analyze_mineral_presence(feo, tio2)
                else:
                    print("Error: Could not make prediction")
            except Exception as e:
                print(f"Error during prediction: {e}")
                print("Note: Moon image may be incomplete. Try using preprocessed patches instead.")
                import traceback
                traceback.print_exc()
