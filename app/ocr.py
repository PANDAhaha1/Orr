import io
import os

import pytesseract
import numpy as np
from PIL import Image, ImageOps, ImageEnhance
from pytesseract import Output

# Mixed Manga OCR languages
OCR_LANGUAGES = os.getenv(
    "OCR_LANGUAGES",
    "eng+jpn+chi_sim+chi_tra+kor"
)

def extract_text(image_bytes: bytes):
    """
    Extract multilingual text from a Manga image.
    Returns text, confidence and position.
    """
    try:
        image = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        # Prepare image for OCR
        image = ImageOps.grayscale(image)
        image = ImageEnhance.Contrast(image).enhance(1.5)

        data = pytesseract.image_to_data(
            image,
            lang=OCR_LANGUAGES,
            config="--oem 1 --psm 11",
            output_type=Output.DICT
        )

        extracted = []

        for i, text in enumerate(data["text"]):
            text = text.strip()

            if not text:
                continue

            try:
                confidence = float(data["conf"][i])
            except (ValueError, TypeError):
                confidence = 0.0

            if confidence < 0:
                continue

            x = data["left"][i]
            y = data["top"][i]
            w = data["width"][i]
            h = data["height"][i]

            extracted.append({
                "text": text,
                "confidence": confidence,
                "position": [
                    [x, y],
                    [x + w, y],
                    [x + w, y + h],
                    [x, y + h]
                ]
            })

        return extracted

    except Exception as error:
        raise RuntimeError(
            f"OCR processing failed: {error}"
        ) from error

