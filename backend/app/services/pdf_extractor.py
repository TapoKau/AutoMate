from pathlib import Path

import pymupdf

def extract_pdf_text(file_path: str) -> str:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("PDF file does not exist")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    extracted_pages = []

    with pymupdf.open(str(path)) as document:
        if not document.is_pdf:
            raise ValueError("Invalid PDF document")

        if document.needs_pass:
            raise ValueError("Password-protected PDF is not supported")

        for page in document:
            page_text = page.get_text()
            extracted_pages.append(page_text)

    extracted_text = "\n".join(extracted_pages).strip()

    return extracted_text