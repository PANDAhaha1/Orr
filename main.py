from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pathlib import Path
import uuid
import io

app = FastAPI(
    title="KHMER MANGA AI",
    description="AI Manga Translator to Khmer"
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED = {".jpg", ".jpeg", ".png", ".webp"}
MAX_SIZE = 15 * 1024 * 1024

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def home():
    return {
        "app": "KHMER MANGA AI",
        "status": "running",
        "version": "1.0"
    }


@app.get("/health")
def health():
    return {"status": "OK"}


@app.post("/upload")
async def upload_manga(file: UploadFile = File(...)):

    ext = Path(file.filename or "").suffix.lower()

    if ext not in ALLOWED:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP are supported"
        )

    content = await file.read(MAX_SIZE + 1)

    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image is too large. Maximum 15 MB."
        )

    try:
        image = Image.open(io.BytesIO(content))
        image.verify()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file"
        )

    filename = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / filename

    path.write_bytes(content)

    return {
        "success": True,
        "filename": filename,
        "image_url": f"/uploads/{filename}",
        "original_text": None,
        "khmer_translation": None,
        "message": "Image uploaded successfully"
  }
  
