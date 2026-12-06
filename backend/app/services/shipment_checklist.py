def build_shipment_checklist(shipment_reference, expected_types, documents):
    """Report which expected document types have arrived for one shipment."""
    if not shipment_reference or not shipment_reference.strip():
        raise ValueError("A shipment reference is required")

    received_types = {
        document["document_type"]
        for document in documents
        if document["shipment_reference"] == shipment_reference
    }

    rows = [
        {
            "document_type": document_type,
            "status": "received" if document_type in received_types else "missing",
        }
        for document_type in dict.fromkeys(expected_types)
    ]

    return {
        "shipment_reference": shipment_reference,
        "expected_count": len(rows),
        "received_count": sum(row["status"] == "received" for row in rows),
        "documents": rows,
    }
