from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Hash import SHA256

VERSION = b"\x01"  # version 1 for this format

def encrypt_bytes(data: bytes, password: str) -> bytes:
    """Encrypt bytes with AES-GCM using a password."""
    salt = get_random_bytes(16)  # for PBKDF2
    key = PBKDF2(password, salt, dkLen=32, count=100_000, hmac_hash_module=SHA256)
    iv = get_random_bytes(12)    # GCM nonce
    cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    
    # Format: version | salt | iv | tag | ciphertext
    return VERSION + salt + iv + tag + ciphertext

def decrypt_bytes(blob: bytes, password: str) -> bytes:
    """Decrypt bytes encrypted by encrypt_bytes()."""
    if len(blob) < 1 + 16 + 12 + 16:  # min length check
        raise ValueError("Invalid encrypted data: too short")
    
    version = blob[0:1]
    if version != VERSION:
        raise ValueError(f"Unsupported version: {version}")
    
    salt = blob[1:17]
    iv = blob[17:29]
    tag = blob[29:45]
    ciphertext = blob[45:]
    
    key = PBKDF2(password, salt, dkLen=32, count=100_000, hmac_hash_module=SHA256)
    cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
    return cipher.decrypt_and_verify(ciphertext, tag)
