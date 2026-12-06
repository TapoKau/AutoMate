import pytest

from backend.app.security.file_integrity import (
    generate_file_hash,
    verify_file_integrity,
)

def test_hash_length(tmp_path):

    document = tmp_path / "invoice.pdf"
    document.write_bytes(b"Invoice total: R11500")

    fingerprint = generate_file_hash(document)

    assert len(fingerprint) == 64

def test_identical_documents(tmp_path):

    first = tmp_path / "invoice_1.pdf"
    second = tmp_path / "invoice_2.pdf"

    first.write_bytes(b"Invoice total: R11500")
    second.write_bytes(b"Invoice total: R11500")

    assert generate_file_hash(first) == generate_file_hash(second)

def test_document_integrity(tmp_path):

    document = tmp_path / "invoice.pdf"
    document.write_bytes(b"Invoice total: R11500")

    original_hash = generate_file_hash(document)

    assert verify_file_integrity(
        document,
        original_hash
    ) is True

def test_detect_document_modification(tmp_path):

    document = tmp_path / "invoice.pdf"
    document.write_bytes(b"Invoice total: R11500")

    original_hash = generate_file_hash(document)

    document.write_bytes(b"Invoice total: R15500")

    assert verify_file_integrity(
        document,
        original_hash
    ) is False

def test_missing_document(tmp_path):

    with pytest.raises(FileNotFoundError):

        generate_file_hash(
            tmp_path / "missing.pdf"
        )