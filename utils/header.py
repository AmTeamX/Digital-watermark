from __future__ import annotations

import struct
from typing import Tuple

MAGIC = b"STEG01"  # 6 bytes


def build_header(bits_per_channel: int, salt: bytes, ext: str, payload_len: int) -> bytes:
    # Build the header that stores metadata about the hidden file
    ext = ext.lower().lstrip('.')
    
    # Validation checks
    if len(ext) > 16:
        raise ValueError("File extension too long (max 16 characters).")
    if len(salt) > 255:
        raise ValueError("Salt too long.")
    
    # Build header byte by byte
    header = bytearray()
    header += MAGIC  # Magic identifier (6 bytes)
    header += bytes([bits_per_channel & 0xFF])  # Bits per channel (1 byte)
    header += bytes([len(salt) & 0xFF])  # Salt length (1 byte)
    header += salt  # Salt data (variable)
    header += bytes([len(ext) & 0xFF])  # Extension length (1 byte)
    header += ext.encode('ascii')  # Extension (variable)
    header += struct.pack('>Q', payload_len)  # Payload length (8 bytes, big endian)
    
    return bytes(header)


def parse_header(blob: bytes) -> Tuple[int, bytes, str, int, int]:
    # Parse header and return (bpc, salt, ext, payload_len, header_len).
    # Check magic bytes first
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 1 + 1 + 1 + 8:
        raise ValueError("Magic not found or blob too short.")
    
    idx = len(MAGIC)
    
    # Read bits per channel
    bpc = blob[idx]
    idx += 1
    
    # Read salt
    salt_len = blob[idx]
    idx += 1
    if len(blob) < idx + salt_len + 1:
        raise ValueError("Header truncated (salt).")
    salt = blob[idx: idx + salt_len]
    idx += salt_len
    
    # Read extension
    ext_len = blob[idx]
    idx += 1
    if len(blob) < idx + ext_len + 8:
        raise ValueError("Header truncated (ext/len).")
    ext = blob[idx: idx + ext_len].decode('ascii')
    idx += ext_len
    
    # Read payload length
    payload_len = struct.unpack('>Q', blob[idx: idx + 8])[0]
    idx += 8
    
    return int(bpc), salt, ext, int(payload_len), idx