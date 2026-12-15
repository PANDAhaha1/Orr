
import easyocr
import numpy as np
from PIL import Image
import io

_reader = None

def get_reader():
    global _reader

    if _reader is None:
        _reader = easyocr.Reader(
            ['ja', 'en', 'ko', 'ch_sim', 'ch_tra'],
            gpu=False
        )

    return _reader


def extract_text(image_bytes: bytes):
    image = Image.open(
        io.BytesIO(image_bytes)
    ).convert("RGB")

    image_array = np.array(image)

    reader = get_reader()

    results = reader.readtext(image_array)

    extracted = []

    for box, text, confidence in results:
        extracted.append({
            "text": text,
            "confidence": float(confidence),
            "position": box
        })

    return extracted
  
