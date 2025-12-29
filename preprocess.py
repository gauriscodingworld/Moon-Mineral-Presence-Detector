import rasterio
from rasterio.warp import reproject, Resampling
from rasterio import windows
import numpy as np
import os

# Paths
IMG_PATH = "data/moon_img.tif"
FEO_PATH = "data/feo.tif"
TIO2_PATH = "data/tio2.tif"

OUT_DIR = "data/patches"
os.makedirs(OUT_DIR, exist_ok=True)

PATCH_SIZE = 256

def load_tif(path, max_rows=None):
    """Load TIF file and return data array
    
    Args:
        path: Path to TIF file
        max_rows: Optional limit on number of rows to read (useful for corrupted/incomplete files)
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    
    try:
        with rasterio.open(path) as src:
            # Check file metadata first
            print(f"  File: {path}")
            print(f"  Shape: {src.height} x {src.width}, Bands: {src.count}, Dtype: {src.dtypes[0]}")
            
            # Limit rows if specified (for incomplete files)
            height = min(src.height, max_rows) if max_rows else src.height
            if max_rows and max_rows < src.height:
                print(f"  Warning: Limiting read to {max_rows} rows due to file size limit")
            
            # Try reading in chunks for very large files or corrupted files
            try:
                if max_rows and max_rows < src.height:
                    # Read limited rows
                    window = windows.Window(0, 0, src.width, height)
                    data = src.read(1, window=window)
                else:
                    data = src.read(1)
            except Exception as e:
                print(f"  Warning: Direct read failed, trying chunked read...")
                # Read in chunks if direct read fails
                data = np.zeros((height, src.width), dtype=src.dtypes[0])
                chunk_size = 1000
                rows_read = 0
                for i in range(0, height, chunk_size):
                    end_i = min(i + chunk_size, height)
                    try:
                        window = windows.Window(0, i, src.width, end_i - i)
                        chunk = src.read(1, window=window)
                        data[i:end_i, :] = chunk
                        rows_read = end_i
                    except Exception as chunk_error:
                        print(f"  Warning: Failed to read rows {i}-{end_i}, stopping at row {rows_read}")
                        # Truncate data to what we successfully read
                        data = data[:rows_read, :]
                        break
            
            # Handle nodata values
            if src.nodata is not None:
                data = np.where(data == src.nodata, 0, data)
            
            return data, src
    except Exception as e:
        raise IOError(f"Failed to read {path}: {str(e)}. File may be corrupted or incomplete.")

def resample_to_match(source_path, target_shape, target_transform, target_crs):
    """Resample a raster to match target shape and transform"""
    with rasterio.open(source_path) as src:
        source_data = src.read(1)
        if src.nodata is not None:
            source_data = np.where(source_data == src.nodata, 0, source_data)
        
        # Create destination array
        destination = np.zeros(target_shape, dtype=source_data.dtype)
        
        # Reproject/resample
        reproject(
            source=source_data,
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=target_transform,
            dst_crs=target_crs,
            resampling=Resampling.bilinear
        )
        
        return destination

def create_patches():
    print("Loading data...")
    
    # Load main image (reference for size and projection)
    # Try to load full image, but limit to 8000 rows if file is corrupted
    try:
        img, img_src = load_tif(IMG_PATH)
    except IOError as e:
        print(f"Error loading full image: {e}")
        print("Attempting to load partial image (first 8000 rows)...")
        img, img_src = load_tif(IMG_PATH, max_rows=8000)
    
    print(f"Image shape: {img.shape}")
    
    # Check if FeO and TiO2 files exist
    feo_exists = os.path.exists(FEO_PATH)
    tio2_exists = os.path.exists(TIO2_PATH)
    
    if not feo_exists:
        raise FileNotFoundError(f"FeO file not found: {FEO_PATH}")

    # Load or resample FeO to match image
    feo_data, feo_src = load_tif(FEO_PATH)
    print(f"FeO shape: {feo_data.shape}")
    
    if feo_data.shape != img.shape:
        print(f"Resampling FeO from {feo_data.shape} to {img.shape}...")
        feo = resample_to_match(FEO_PATH, img.shape, img_src.transform, img_src.crs)
    else:
        feo = feo_data
    
    # Handle TiO2 - resample if exists, otherwise create placeholder
    if tio2_exists:
        tio2_data, tio2_src = load_tif(TIO2_PATH)
        print(f"TiO2 shape: {tio2_data.shape}")
        
        if tio2_data.shape != img.shape:
            print(f"Resampling TiO2 from {tio2_data.shape} to {img.shape}...")
            tio2 = resample_to_match(TIO2_PATH, img.shape, img_src.transform, img_src.crs)
        else:
            tio2 = tio2_data
    else:
        print(f"Warning: TiO2 file not found at {TIO2_PATH}")
        print("Creating placeholder TiO2 data (zeros) - you may want to download the actual dataset")
        tio2 = np.zeros_like(img)
    
    h, w = img.shape
    count = 0

    print("Creating 256x256 patches...")

    for i in range(0, h - PATCH_SIZE + 1, PATCH_SIZE):
        for j in range(0, w - PATCH_SIZE + 1, PATCH_SIZE):

            img_patch = img[i:i+PATCH_SIZE, j:j+PATCH_SIZE]
            feo_patch = feo[i:i+PATCH_SIZE, j:j+PATCH_SIZE]
            tio2_patch = tio2[i:i+PATCH_SIZE, j:j+PATCH_SIZE]

            # Skip empty regions (check for all zeros or very low values)
            if np.all(img_patch == 0) or np.mean(img_patch) < 1e-6:
                continue

            np.save(f"{OUT_DIR}/img_{count}.npy", img_patch)
            np.save(f"{OUT_DIR}/feo_{count}.npy", np.array(feo_patch.mean()))
            np.save(f"{OUT_DIR}/tio2_{count}.npy", np.array(tio2_patch.mean()))

            count += 1

    print("Done! Total patches:", count)

if __name__ == "__main__":
    create_patches()
