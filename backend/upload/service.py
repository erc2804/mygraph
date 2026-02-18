import pypdf
import mammoth
import io
from fastapi import UploadFile

SUPPORTED_TYPES = [
    "application/pdf",
    "text/plain",
    "text/markdown",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
]


async def extract_text_from_file(file: UploadFile) -> str:
    content = await file.read()
    mime = file.content_type

    if mime not in SUPPORTED_TYPES:
        raise ValueError(f"Nicht unterstütztes Dateiformat: {mime}")

    if mime == "application/pdf":
        try:
            reader = pypdf.PdfReader(io.BytesIO(content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            raise ValueError(f"PDF-Datei konnte nicht gelesen werden: {str(e)}")

    if mime in ["text/plain", "text/markdown"]:
        return content.decode("utf-8")

    if mime in [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
    ]:
        try:
            result = mammoth.extract_raw_text(io.BytesIO(content))
            return result.value
        except Exception as e:
            raise ValueError(f"Word-Datei konnte nicht gelesen werden: {str(e)}")

    raise ValueError(f"Nicht unterstütztes Dateiformat: {mime}")
