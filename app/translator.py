
from deep_translator import GoogleTranslator


def translate_text(text: str) -> str:
    """
    Translate manga text into Khmer.
    """

    if not text or not text.strip():
        return ""

    try:
        translator = GoogleTranslator(
            source="auto",
            target="km"
        )

        result = translator.translate(text)

        return result if result else text

    except Exception as error:
        print(f"Translation error: {error}")
        return text


def translate_many(texts: list) -> list:
    """
    Translate multiple manga text blocks.
    """

    translated = []

    for text in texts:
        result = translate_text(text)

        translated.append({
            "original": text,
            "khmer": result
        })

    return translated
  
