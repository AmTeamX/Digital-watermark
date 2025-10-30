from __future__ import annotations

import hashlib


def derive_key(password: str, salt: bytes, rounds: int = 100_000, dklen: int = 32) -> bytes:
    pw_bytes = password.encode("utf-8")
    key = hashlib.pbkdf2_hmac("sha256", pw_bytes, salt, rounds, dklen=dklen)
    return key


def keystream(key: bytes, length: int) -> bytes:
    out = bytearray()
    ctr = 0
    
    while len(out) < length:
        ctr_bytes = ctr.to_bytes(8, "big")
        hash_result = hashlib.sha256(key + ctr_bytes).digest()
        out.extend(hash_result)
        ctr += 1
    
    return bytes(out[:length])


def xor_bytes(a: bytes, b: bytes) -> bytes:
    result = bytes(x ^ y for x, y in zip(a, b))
    return result