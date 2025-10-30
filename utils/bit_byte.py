import numpy as np


def bytes_to_bits_le(data: bytes) -> np.ndarray:
    if not data:
        return np.zeros(0, dtype=np.uint8)
    
    arr = np.frombuffer(data, dtype=np.uint8)
    bits = np.unpackbits(arr, bitorder="little")
    return bits


def bits_to_bytes_le(bits: np.ndarray) -> bytes:
    if bits.size == 0:
        return b""
    
    # Need to pad to make it multiple of 8
    pad = (-bits.size) % 8
    if pad:
        bits = np.pad(bits, (0, pad), mode="constant")
    
    packed = np.packbits(bits, bitorder="little")
    return packed.tobytes()