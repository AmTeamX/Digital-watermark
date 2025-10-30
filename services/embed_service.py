from __future__ import annotations

import os
from typing import Optional

import numpy as np

from utils.bit_byte import bytes_to_bits_le
from utils.crypto import derive_key, keystream, xor_bytes
from utils.header import build_header
from utils.image_cap import image_capacity_bits, load_rgb_image, save_rgb_image
from utils.stego_core import embed_bits_in_image


def embed(host_path: str, secret_path: str, out_path: str, *, bits_per_channel: int = 1, password: Optional[str] = None) -> None:
    # Embed a secret file into a host image and write the stego image.
    host = load_rgb_image(host_path)

    with open(secret_path, 'rb') as f:
        secret_bytes = f.read()

    ext = os.path.splitext(secret_path)[1].lstrip('.') or 'bin'

    # Encrypt password 
    salt = os.urandom(16) if password else b''
    if password:
        key = derive_key(password, salt)
        stream = keystream(key, len(secret_bytes))
        enc_payload = xor_bytes(secret_bytes, stream)
    else:
        enc_payload = secret_bytes

    header = build_header(bits_per_channel, salt, ext, len(secret_bytes))
    payload_bits = bytes_to_bits_le(header + enc_payload)

    # Check if image has enough capacity
    cap_bits = image_capacity_bits(host, bits_per_channel)
    if payload_bits.size > cap_bits:
        need = (payload_bits.size + 7) // 8
        have = cap_bits // 8
        raise ValueError(
            f"Payload is too large: need ~{need} bytes capacity, host provides ~{have} bytes with bpc={bits_per_channel}."
        )

    stego = embed_bits_in_image(host, payload_bits, bits_per_channel)
    
    save_rgb_image(stego, out_path)