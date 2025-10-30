from __future__ import annotations

import numpy as np


def embed_bits_in_image(arr: np.ndarray, bits: np.ndarray, bits_per_channel: int) -> np.ndarray:
    # Embed bits into the LSBs of image array using specified bits per channel.
    # Validate bits per channel
    if bits_per_channel not in (1, 2):
        raise ValueError("bits_per_channel must be 1 or 2.")
    
    # Flatten the image array to work with channels
    flat = arr.reshape(-1)
    
    # Calculate total available slots
    total_slots = flat.size * bits_per_channel
    
    if bits.size > total_slots:
        raise ValueError("Payload too large for the host image and selected bpc.")

    # Pad with zeros if needed to fill all slots
    if bits.size < total_slots:
        bits = np.pad(bits, (0, total_slots - bits.size), mode="constant")

    # Group bits by how many we're embedding per channel
    groups = bits.reshape(-1, bits_per_channel)
    
    # Calculate weights for each bit position [1,2] for bpc=2 or [1] for bpc=1
    weights = (1 << np.arange(bits_per_channel, dtype=np.uint8))
    
    # Combine bits into values
    vals = (groups * weights).sum(axis=1).astype(np.uint8)

    # Clear the LSB(s) in original image
    mask_val = 0xFF ^ ((1 << bits_per_channel) - 1)
    mask = np.uint8(mask_val)
    
    # Embed the values
    out = (flat & mask) | vals
    
    return out.reshape(arr.shape)


def extract_all_bits(arr: np.ndarray, bits_per_channel: int) -> np.ndarray:
    # Extract all LSB bits from the image according to bits_per_channel.
    if bits_per_channel not in (1, 2):
        raise ValueError("bits_per_channel must be 1 or 2.")
    
    # Flatten image
    flat = arr.reshape(-1)
    
    # Get LSB values
    vals = flat & ((1 << bits_per_channel) - 1)
    
    # Expand vals into individual bits (little-endian)
    parts = []
    for k in range(bits_per_channel):
        part = ((vals >> k) & 1).astype(np.uint8)
        parts.append(part)
    
    bits = np.stack(parts, axis=1).reshape(-1)
    
    return bits