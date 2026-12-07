import argparse

from backend.app.services.checklist_export import export_shipment_checklist
from backend.app.db.client import get_supabase
from backend.app.services.document_classifier import DocumentType
from backend.app.services.shipment_checklist import build_shipment_checklist


DEFAULT_EXPECTED = ["invoice", "sad500", "road_manifest", "transporter_invoice"]


def main():
    parser = argparse.ArgumentParser(
        description="Show received and missing document types for a shipment."
    )
    parser.add_argument("shipment_reference", help="Shipment reference, e.g. DEMO-001")
    parser.add_argument(
        "--expected",
        nargs="+",
        choices=[kind.value for kind in DocumentType if kind != DocumentType.UNKNOWN],
        default=None,
        help="Document types required for this shipment.",
    )

    parser.add_argument("--excel", metavar="FILE.xlsx", help="Save the checklist to Excel")
    args = parser.parse_args()
    reference = args.shipment_reference.strip()
    if not reference:
        parser.error("Enter a shipment reference.")

    database = get_supabase()
    expected_types = args.expected
    if expected_types is None:
        saved = (
            database.table("shipment_requirements")
            .select("expected_types")
            .eq("shipment_reference", reference)
            .limit(1)
            .execute()
        )
        expected_types = saved.data[0]["expected_types"] if saved.data else DEFAULT_EXPECTED
    documents = []
    offset = 0
    while True:
        rows = (
            database.table("shipment_documents")
            .select("document_id, documents(document_type)")
            .eq("shipment_reference", reference)
            .order("document_id")
            .range(offset, offset + 99)
            .execute()
            .data
        )
        if not rows:
            break

        for row in rows:
            documents.append({
                "shipment_reference": reference,
                "document_type": row["documents"]["document_type"],
            })
        offset += len(rows)

        checklist = build_shipment_checklist(reference, expected_types, documents)
    print(f"{reference}: {checklist['received_count']} of {checklist['expected_count']} received")

    if not documents:
        print("  No documents are linked to this reference. Check the spelling.")

    for item in checklist["documents"]:
        print(f"  {item['document_type']}: {item['status']}")

    if args.excel:
        path = export_shipment_checklist(checklist, args.excel)
        print(f"Excel checklist saved to {path}")


if __name__ == "__main__":
    main()
