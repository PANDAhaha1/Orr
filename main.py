
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pathlib import Path
import io
import uuid

from app.ocr import extract_text
from app.translator import translate_many
from app.image_editor import render_manga

app = FastAPI(title="KHMER MANGA AI")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

@app.get("/")
def home():
    return {
        "app": "KHMER MANGA AI",
        "status": "running",
        "message": "Welcome to Khmer Manga AI"
    }

@app.get("/health")
def health():
    return {"status": "OK"}

@app.post("/translate")
async def translate_manga(file: UploadFile = File(...)):

    ext = Path(file.filename or "").suffix.lower()

    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(400, "Unsupported image format")

    content = await file.read(15 * 1024 * 1024 + 1)

    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(413, "Image too large")

    try:
        Image.open(io.BytesIO(content)).verify()
    except Exception:
        raise HTTPException(400, "Invalid image")

    try:
        # Step 1: OCR
        detected = extract_text(content)

        if not detected:
            return {
                "success": False,
                "message": "No text detected"
            }

        # Step 2: Translate
        texts = [item["text"] for item in detected]
        translated = translate_many(texts)

        # Step 3: Combine text and positions
        results = []

        for original, translation in zip(detected, translated):
            results.append({
                "position": original["position"],
                "khmer": translation["khmer"]
            })

        # Step 4: Render translated image
        output = render_manga(content, results)

        filename = uuid.uuid4().hex + ".png"
        (UPLOAD_DIR / filename).write_bytes(output)

        return {
            "success": True,
            "original_text": texts,
            "khmer_translation": [
                item["khmer"] for item in translated
            ],
            "translated_image_url": f"/uploads/{filename}"
        }

    except Exception as error:
        raise HTTPException(
            500,
            detail=f"Translation failed: {str(error)}"
        )
        
