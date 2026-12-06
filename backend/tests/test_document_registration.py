import shutil
from unittest.mock import Mock

import pymupdf

from backend.app.security.file_integrity import generate_file_hash
from backend.app.services import document_registration as registration


def test_renamed_invoice_returns_existing_id(tmp_path, monkeypatch):
    original = tmp_path / "invoice_001.pdf"
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), "TAX INVOICE INV-001")
        pdf.save(str(original))

    renamed = tmp_path / "copy_from_email.pdf"
    shutil.copyfile(original, renamed)

    database = Mock()
    table = database.table.return_value
    lookup = table.select.return_value.eq
    lookup.return_value.limit.return_value.execute.return_value.data = [
        {"id": "original-document-id"}
    ]

    extract = Mock()
    monkeypatch.setattr(registration, "extract_pdf_text", extract)

    result = registration.register_document(str(renamed), database=database)

    database.table.assert_called_once_with("documents")
    lookup.assert_called_once_with("sha256_hash", generate_file_hash(str(original)))
    assert result["document_id"] == "original-document-id"
    assert result["duplicate"] is True
    assert result["registered"] is False
    extract.assert_not_called()
    table.insert.assert_not_called()