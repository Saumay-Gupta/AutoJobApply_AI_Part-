
import os
import subprocess
import tempfile

import fitz  # PyMuPDF

from docx import Document


class ResumeExtractionService:

    def extract_text(self, file_bytes: bytes, filename: str) -> str:

        extension = os.path.splitext(filename)[1].lower()

        if extension == ".pdf":
            return self._extract_pdf(file_bytes)

        elif extension == ".docx":
            return self._extract_docx(file_bytes)

        elif extension == ".doc":
            return self._extract_doc(file_bytes)

        else:
            raise ValueError("Unsupported resume format.")

    def _extract_pdf(self, file_bytes: bytes) -> str:

        text = []

        with fitz.open(
            stream=file_bytes,
            filetype="pdf"
        ) as document:

            for page in document:
                text.append(page.get_text())

        return "\n".join(text).strip()

    def _extract_docx(self, file_bytes: bytes) -> str:

        from io import BytesIO

        document = Document(BytesIO(file_bytes))

        text = []

        # Extract paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                text.append(" | ".join(row_text))

        return "\n".join(text).strip()

    def _extract_doc(self, file_bytes: bytes) -> str:

        with tempfile.TemporaryDirectory() as temp_dir:

            input_path = os.path.join(
                temp_dir,
                "resume.doc"
            )

            with open(input_path, "wb") as file:
                file.write(file_bytes)

            subprocess.run(
                [
                    "soffice",
                    "--headless",
                    "--convert-to",
                    "docx",
                    "--outdir",
                    temp_dir,
                    input_path
                ],
                check=True,
                capture_output=True,
                text=True,
                timeout=60
            )

            converted_path = os.path.join(
                temp_dir,
                "resume.docx"
            )

            if not os.path.exists(converted_path):
                raise ValueError("DOC conversion failed.")

            with open(converted_path, "rb") as file:
                converted_bytes = file.read()

            return self._extract_docx(converted_bytes)


resume_extraction_service = ResumeExtractionService()
