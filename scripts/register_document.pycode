from backend.app.db.client import get_supabase

from backend.app.security.file_integrity import (
    generate_file_hash,
)

from backend.app.services.document_validator import (
    validate_pdf,
)

from backend.app.services.pdf_extractor import (
    extract_pdf_text,
)

from backend.app.services.document_classifier import (
    classify_document,
)

def main():

    file_path = "data/sample/sample_invoice_001.pdf"

    metadata = validate_pdf(file_path)

    fingerprint = generate_file_hash(file_path)

    extracted_text = extract_pdf_text(file_path)

    document_type = classify_document(
        extracted_text
    )

    database = get_supabase()

    existing = (
        database.table("documents")
        .select("id")
        .eq("sha256_hash", fingerprint)
        .limit(1)
        .execute()
    )

    if existing.data:
        print("Duplicate document detected")
        return

    record = {
        "filename": metadata["filename"],
        "document_type": document_type.value,
        "sha256_hash": fingerprint,
        "file_size": metadata["file_size"],
        "page_count": metadata["page_count"],
        "status": "received",
    }

    result = (
        database.table("documents")
        .insert(record)
        .execute()
    )

    print("Document registered successfully")
    print(result.data)

if __name__ == "__main__":
    main()