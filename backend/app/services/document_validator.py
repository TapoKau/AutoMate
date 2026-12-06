from pathlib import Path

import pymupdf

MAX_FILE_SIZE = 25 * 1024 * 1024
MAX_PAGES = 500

class DocumentValidationError(ValueError):
    pass

def validate_pdf(file_path: str) -> dict:

    path = Path(file_path)

    if not path.is_file():
        raise DocumentValidationError(
            "Document does not exist"
        )

    if path.suffix.lower() != ".pdf":
        raise DocumentValidationError(
            "Unsupported file extension"
        )

    file_size = path.stat().st_size

    if file_size == 0:
        raise DocumentValidationError(
            "Document is empty"
        )

    if file_size > MAX_FILE_SIZE:
        raise DocumentValidationError(
            "Document exceeds maximum file size"
        )

    with path.open("rb") as file:

        if file.read(5) != b"%PDF-":
            raise DocumentValidationError(
                "Invalid PDF file signature"
            )

    try:
        with pymupdf.open(str(path)) as document:

            if not document.is_pdf:
                raise DocumentValidationError(
                    "Invalid PDF document"
                )

            if document.needs_pass:
                raise DocumentValidationError(
                    "Password-protected PDF"
                )

            if document.page_count == 0:
                raise DocumentValidationError(
                    "PDF contains no pages"
                )

            if document.page_count > MAX_PAGES:
                raise DocumentValidationError(
                    "PDF exceeds maximum page count"
                )

            return {
                "filename": path.name,
                "file_size": file_size,
                "page_count": document.page_count,
                "status": "validated"
            }

    except pymupdf.FileDataError as error:
        raise DocumentValidationError(
            "Corrupted or unreadable PDF"
        ) from error