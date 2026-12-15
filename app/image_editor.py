
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import io


FONT_PATH = "assets/NotoSansKhmer-VariableFont_wdth,wght.ttf"


def render_manga(image_bytes: bytes, translations: list):
    """
    Add Khmer translations to detected manga text regions.

    translations format:
    [
        {
            "position": [[x1,y1], [x2,y2], [x3,y3], [x4,y4]],
            "khmer": "សួស្តី!"
        }
    ]
    """

    image = Image.open(
        io.BytesIO(image_bytes)
    ).convert("RGB")

    draw = ImageDraw.Draw(image)

    if not Path(FONT_PATH).exists():
        raise FileNotFoundError(
            "Khmer font not found: " + FONT_PATH
        )

    for item in translations:
        points = [
            (int(p[0]), int(p[1]))
            for p in item["position"]
        ]

        text = item["khmer"]

        if len(points) < 3 or not text:
            continue

        # Cover original text region
        draw.polygon(
            points,
            fill="white"
        )

        left = min(p[0] for p in points)
        top = min(p[1] for p in points)
        right = max(p[0] for p in points)
        bottom = max(p[1] for p in points)

        width = max(1, right - left)
        height = max(1, bottom - top)

        font_size = max(12, min(28, height // 2))

        font = ImageFont.truetype(
            FONT_PATH,
            font_size
        )

        # Draw translated Khmer text
        draw.text(
            (left + 3, top + 3),
            text,
            fill="black",
            font=font
        )

    output = io.BytesIO()

    image.save(
        output,
        format="PNG"
    )

    return output.getvalue()
  
