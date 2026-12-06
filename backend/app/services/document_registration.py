from postgrest.exceptions import APIError

from backend.app.db.client import get_supabase
from backend.app.security.file_integrity import generate_file_hash
from backend.app.services.document_validator import validate_pdf
from backend.app.services.pdf_extractor import extract_pdf_text
from backend.app.services.document_classifier import classify_document, DocumentType

def register_document(file_path: str, database=None) -> dict:

    metadata = validate_pdf(file_path)
    fingerprint = generate_file_hash(file_path)

    if database is None:
        database = get_supabase()

    existing = (
        database.table("documents")
        .select("id")
        .eq("sha256_hash", fingerprint)
        .limit(1)
        .execute()
    )

    if existing.data:
        return {
            "registered": False,
            "duplicate": True,
            "message": "Duplicate document detected",
            "document_id": existing.data[0]["id"],
        }

    extracted_text = extract_pdf_text(file_path)
    document_type = classify_document(extracted_text)

    status = (
        "review_required"
        if document_type == DocumentType.UNKNOWN
        else "received"
    )

    record = {
        "filename": metadata["filename"],
        "document_type": document_type.value,
        "sha256_hash": fingerprint,
        "file_size": metadata["file_size"],
        "page_count": metadata["page_count"],
        "status": status,
    }

    try:
        result = (
            database.table("documents")
            .insert(record)
            .execute()
        )

    except APIError as error:
        if error.code == "23505":

            existing = (
                database.table("documents")
                .select("id")
                .eq("sha256_hash", fingerprint)
                .limit(1)
                .execute()
            )

            if existing.data:
                return {
                    "registered": False,
                    "duplicate": True,
                    "message": "Duplicate document detected",
                    "document_id": existing.data[0]["id"],
                }

        raise

    return {
        "registered": True,
        "duplicate": False,
        "message": "Document registered successfully",
        "document": result.data[0],
    }
