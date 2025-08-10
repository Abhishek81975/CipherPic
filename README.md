# StegaGuard - Steganography Tool (Starter Repo)

This is a starter local project that demonstrates **LSB steganography** (embed/extract) and a simple **LSB detector** (statistical heuristic) with a Streamlit UI.

## Features included
- Embed text into PNG/JPEG images using LSB (1 or 2 bits per channel).
- Optional AES-GCM encryption of the payload (password-protected).
- Extract payload from stego images and decrypt if needed.
- Simple detector: statistical LSB analysis returns a likelihood score for hidden data.
- Streamlit app `app.py` with tabs: Embed / Extract / Detect.
- Example demo images included (`original.png`, `stego.png`, `difference.png`).

## Run locally
1. Create and activate a Python virtualenv (recommended).
2. Install requirements:
```
pip install -r requirements.txt
```
3. Run Streamlit app:
```
streamlit run app.py
```
4. Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Notes
- This starter does **not** include an ML detector model. There is a simple heuristic detector implemented in `detect.py`. You can add a trained PyTorch model later and call it from `detect.predict_with_model()`.
- For robust steganalysis you would generate datasets, train a CNN on residuals, and replace the heuristic with the trained model.

## Files
- `app.py` - Streamlit UI
- `embed.py` - LSB embedding/extraction utilities
- `crypto.py` - AES-GCM password encryption helpers (PyCryptodome)
- `detect.py` - Statistical LSB detector (heuristic)
- `train_detector.py` - Starter skeleton for training (PyTorch) — optional
- `requirements.txt` - Python deps
- `demo_images/` - original, stego, and difference images for demo

Enjoy — try embedding and extracting messages and run the detector to see scores.\n