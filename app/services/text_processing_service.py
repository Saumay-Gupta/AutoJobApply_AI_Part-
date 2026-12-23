
import re
import unicodedata


class TextProcessingService:

    def clean_job_description(self, text: str) -> str:

        # Normalize Unicode characters
        text = unicodedata.normalize("NFKC", text)

        # Remove email addresses
        text = re.sub(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
            '',
            text
        )

        # Remove phone-like sequences
        text = re.sub(
            r'(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)',
            '',
            text
        )

        # Remove URLs
        text = re.sub(
            r'https?://\S+|www\.\S+',
            '',
            text,
            flags=re.IGNORECASE
        )

        # Remove excessive punctuation
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[?]{2,}', '?', text)

        # Normalize spaces
        text = re.sub(r'[ \t]+', ' ', text)

        # Remove unnecessary blank lines
        text = re.sub(r'\n\s*\n+', '\n\n', text)

        return text.strip()


text_processing_service = TextProcessingService()
