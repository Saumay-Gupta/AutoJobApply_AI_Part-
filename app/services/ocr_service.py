
import os
import base64
from dotenv import load_dotenv

load_dotenv()
from groq import Groq


class OCRService:

    def __init__(self):
        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY"),
            timeout=60.0,
            max_retries=2
        )

        self.model = os.getenv(
            "GROQ_VISION_MODEL",
            "qwen/qwen3.8-27b"
        )

    def extract_text(
        self,
        image_bytes: bytes,
        content_type: str = "image/jpeg"
    ) -> str:

        if not image_bytes:
            raise ValueError("Image is empty.")

        # Convert image bytes to Base64
        base64_image = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        image_data_url = (
            f"data:{content_type};base64,{base64_image}"
        )

        # Send image to Groq Vision
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an OCR engine. "
                        "Extract all readable text from the image. "
                        "Preserve the original wording, numbers, "
                        "email addresses, phone numbers and URLs. "
                        "Maintain headings and paragraph structure. "
                        "Do not summarize, explain, interpret or "
                        "add information. Return only the extracted "
                        "text. If no readable text exists, return "
                        "an empty string."
                    )
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Extract the complete job description "
                                "from this image."
                            )
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_data_url
                            }
                        }
                    ]
                }
            ],
            temperature=0,
            max_completion_tokens=4096
        )

        extracted_text = (
            completion.choices[0].message.content or ""
        )

        return extracted_text.strip()


ocr_service = OCRService()
