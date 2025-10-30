from __future__ import annotations

import os
from typing import Optional

from utils.bit_byte import bits_to_bytes_le
from utils.crypto import derive_key, keystream, xor_bytes
from utils.header import parse_header
from utils.image_cap import load_rgb_image
from utils.stego_core import extract_all_bits


def extract(stego_path: str, out_path: Optional[str] = None, *, bits_per_channel: Optional[int] = None, password: Optional[str] = None) -> str:
    # Extract the hidden payload from a stego image and write it to disk.
    stego = load_rgb_image(stego_path)

    # Try different bits per channel if not specified
    candidates = [bits_per_channel] if bits_per_channel in (1, 2) else [1, 2]
    last_error = None

    # Try each candidate until one works
    for bpc in candidates:
        try:
            # Extract all bits from image
            bits = extract_all_bits(stego, bpc)
            blob = bits_to_bytes_le(bits)

            # Parse the header to get metadata
            hbpc, salt, ext, payload_len, header_len = parse_header(blob)
            
            # Check bpc must match what we used
            if hbpc != bpc:
                raise ValueError("Header bits-per-channel mismatch.")
                
            total_needed = header_len + payload_len
            if total_needed > len(blob):
                raise ValueError("Stego image does not contain full payload.")

            # Get encrypted payload
            enc_payload = blob[header_len: header_len + payload_len]

            # Check if password is needed
            if salt and not password:
                raise ValueError("This stego payload is password-protected. Provide --password to extract.")

            if salt and password:
                key = derive_key(password, salt)
                stream = keystream(key, len(enc_payload))
                payload = xor_bytes(enc_payload, stream)
            else:
                payload = enc_payload

            if not out_path or os.path.isdir(out_path):
                base = os.path.splitext(os.path.basename(stego_path))[0]
                out_file = f"{base}.extracted.{ext or 'bin'}"
                out_dir = os.path.dirname(out_path) if out_path and os.path.isdir(out_path) else os.path.dirname(stego_path)
                out_path_final = os.path.join(out_dir or '.', out_file)
            else:
                out_path_final = out_path

            with open(out_path_final, 'wb') as f:
                f.write(payload)

            return out_path_final

        except Exception as e:
            last_error = e
            continue

    raise RuntimeError(f"Failed to extract payload: {last_error}")