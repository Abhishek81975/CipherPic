from PIL import Image
import struct

MAGIC = b"STG1"  # 4 bytes magic header
ENCRYPTED_MAGIC = b"ENC1"  # 4 bytes magic header for encrypted data

def _bytes_to_bits(b):
    """Convert bytes to iterable bits."""
    for byte in b:
        for i in range(8):
            yield (byte >> (7 - i)) & 1

def _bits_to_bytes(bits):
    """Convert bits list to bytes."""
    b = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            if i + j < len(bits):
                byte = (byte << 1) | bits[i + j]
            else:
                byte <<= 1
        b.append(byte)
    return bytes(b)

def embed_lsb(image: Image.Image, payload_bytes: bytes, lsb_count: int = 1, is_encrypted: bool = False) -> Image.Image:
    """
    Embed payload_bytes into a PIL image.
    Returns a new PIL image object with the payload embedded.
    """
    img = image.convert('RGB')
    width, height = img.size
    pixels = list(img.getdata())

    payload_len = len(payload_bytes)
    magic_header = ENCRYPTED_MAGIC if is_encrypted else MAGIC
    header = magic_header + struct.pack(">I", payload_len)  # 4-byte length
    data = header + payload_bytes
    bits = list(_bytes_to_bits(data))

    capacity = width * height * 3 * lsb_count
    if len(bits) > capacity:
        raise ValueError(
            f"Payload too large. Capacity={capacity} bits, Need={len(bits)} bits."
        )

    new_pixels = []
    bit_idx = 0
    for (r, g, b) in pixels:
        channels = [r, g, b]
        for ci in range(3):
            for bit_slot in range(lsb_count):
                if bit_idx < len(bits):
                    channels[ci] = (channels[ci] & ~(1 << bit_slot)) | (bits[bit_idx] << bit_slot)
                    bit_idx += 1
        new_pixels.append(tuple(channels))

    out = Image.new('RGB', img.size)
    out.putdata(new_pixels)
    return out

def extract_lsb(image: Image.Image, lsb_count: int = 1, max_bytes: int = 10_000_000) -> bytes:
    """
    Extract payload bytes from a PIL image using the same lsb_count.
    Returns the payload bytes (without header).
    """
    img = image.convert('RGB')
    pixels = list(img.getdata())

    bits = []
    for (r, g, b) in pixels:
        for channel in (r, g, b):
            for bit_slot in range(lsb_count):
                bits.append((channel >> bit_slot) & 1)

    # Read magic + length (64 bits)
    header_bits = bits[:64]
    header = _bits_to_bytes(header_bits)
    if not header.startswith(MAGIC):
        raise ValueError("Magic header not found — probably no payload or wrong LSB count.")

    payload_len = struct.unpack(">I", header[4:8])[0]

    if payload_len > max_bytes:
        raise ValueError("Payload size exceeds maximum allowed bytes.")

    needed_bits = payload_len * 8
    if needed_bits > len(bits) - 64:
        raise ValueError("Image does not contain the full payload.")

    payload_bits = bits[64:64 + needed_bits]
    payload = _bits_to_bytes(payload_bits)
    return payload
