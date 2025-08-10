from PIL import Image
import numpy as np

def lsb_statistic_score(image_path, lsb_count=1):
    """Return a heuristic score (0..1) of how likely the image contains LSB stego.
    Uses simple statistic: proportion of changed LSBs vs random expectation.
    This is a heuristic — not a trained ML model.
    """
    img = Image.open(image_path).convert('RGB')
    arr = np.array(img)
    flat = arr.flatten()
    # take only LSBs
    bits = []
    for bit_slot in range(lsb_count):
        bits.append((flat >> bit_slot) & 1)
    # bits shape: (lsb_count, n)
    bits = np.vstack(bits).reshape(-1)
    # compute proportion of ones
    p1 = bits.mean()
    # ideal random noise ~ 0.5, significant deviation suggests non-random tampering
    score = abs(p1 - 0.5) * 2  # normalized 0..1 (0 -> p1=0.5, 1 -> p1=0 or 1)
    # invert so that larger score -> more likely stego (we want higher when non-random)
    return score

def predict_image(image_path, lsb_count=1):
    """Return small dict with heuristic score and verdict."""
    score = lsb_statistic_score(image_path, lsb_count=lsb_count)
    verdict = "likely_clean" if score < 0.1 else "suspicious" if score < 0.3 else "likely_stego"
    return {"score": float(score), "verdict": verdict}