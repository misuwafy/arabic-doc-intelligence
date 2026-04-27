"""Arabic OCR engine using EasyOCR."""

import easyocr
from PIL import Image
import numpy as np


class ArabicOCR:
    """Extract text from Arabic documents using EasyOCR."""

    def __init__(self):
        self.reader = easyocr.Reader(
            ["ar", "en"], gpu=False, verbose=False
        )

    def extract_text(self, image: Image.Image) -> dict:
        """Extract text from an image.

        Args:
            image: PIL Image object.

        Returns:
            dict with keys: raw_text, lines, confidence
        """
        img_array = np.array(image)
        results = self.reader.readtext(img_array)

        lines = []
        confidences = []
        for bbox, text, conf in results:
            lines.append(text.strip())
            confidences.append(conf)

        raw_text = "\n".join(lines)
        avg_conf = sum(confidences) / len(confidences) if confidences else 0

        return {
            "raw_text": raw_text,
            "lines": lines,
            "confidence": round(avg_conf, 3),
            "detail": [
                {"text": t, "confidence": round(c, 3)}
                for (_, t, c) in results
            ],
        }
