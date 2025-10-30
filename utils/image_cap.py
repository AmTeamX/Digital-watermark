import os

import numpy as np
from PIL import Image


def load_rgb_image(path: str) -> np.ndarray:
    # Load an image and return an (H, W, 3) uint8 numpy array in RGB.
    img = Image.open(path).convert("RGB")
    
    # Convert to numpy array
    arr = np.array(img, dtype=np.uint8)
    
    # Validate it's RGB
    if arr.ndim != 3 or arr.shape[2] != 3:
        raise ValueError("Expected an RGB image.")
    
    return arr


def save_rgb_image(arr: np.ndarray, path: str) -> None:
    # Save (H, W, 3) uint8 array as PNG/BMP to preserve LSBs.
    # Convert array back to PIL image
    img = Image.fromarray(arr, mode="RGB")
    
    # Get file extension
    ext = os.path.splitext(path)[1].lower()
    
    # Force PNG if the extension might lose data
    if ext not in {".png", ".bmp"}:
        # Add .png extension if needed
        path = path + ".png" if not ext else path.replace(ext, ".png")
    
    img.save(path)


def image_capacity_bits(arr: np.ndarray, bits_per_channel: int) -> int:
    # Calculate how many bits can be stored in the image
    h, w, c = arr.shape
    
    # Check RGB images
    if c != 3:
        raise ValueError("Only RGB images are supported for embedding.")
    
    capacity = h * w * c * bits_per_channel
    
    return capacity