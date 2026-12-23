import torch
import easyocr
import numpy as np
from PIL import Image
from io import BytesIO


class OCRService:

    def __init__(self):
        # Load the OCR model once
        self.reader = easyocr.Reader(
            ['en'],
            gpu=torch.cuda.is_available()
        )

    def extract_text(self, image_bytes: bytes) -> str:

        image = Image.open(BytesIO(image_bytes)).convert("RGB")

        image_array = np.array(image)

        results = self.reader.readtext(image_array)

        extracted_text = "\n".join(
            result[1] for result in results
        )

        return extracted_text.strip()


ocr_service = OCRService()
