import pytest
import pymupdf

from backend.app.services.document_validator import (
    validate_pdf,
    DocumentValidationError,
    MAX_FILE_SIZE,
)

def test_valid_pdf(tmp_path):

    path = tmp_path / "invoice.pdf"

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((50, 50), "Synthetic invoice")
        document.save(str(path))

    result = validate_pdf(path)

    assert result["status"] == "validated"
    assert result["page_count"] == 1

def test_missing_file(tmp_path):

    with pytest.raises(DocumentValidationError):
        validate_pdf(tmp_path / "missing.pdf")

def test_unsupported_extension(tmp_path):

    path = tmp_path / "invoice.txt"
    path.write_text("Invoice")

    with pytest.raises(DocumentValidationError):
        validate_pdf(path)

def test_fake_pdf(tmp_path):

    path = tmp_path / "fake_invoice.pdf"
    path.write_bytes(b"This is not a PDF")

    with pytest.raises(DocumentValidationError):
        validate_pdf(path)

def test_empty_pdf(tmp_path):

    path = tmp_path / "empty.pdf"
    path.touch()

    with pytest.raises(DocumentValidationError):
        validate_pdf(path)

def test_oversized_pdf(tmp_path):

    path = tmp_path / "large.pdf"

    with path.open("wb") as file:
        file.truncate(MAX_FILE_SIZE + 1)

    with pytest.raises(DocumentValidationError):
        validate_pdf(path)

def test_corrupted_pdf(tmp_path):

    path = tmp_path / "corrupted.pdf"
    path.write_bytes(b"%PDF-1.7\nInvalid content")

    with pytest.raises(DocumentValidationError):
        validate_pdf(path)