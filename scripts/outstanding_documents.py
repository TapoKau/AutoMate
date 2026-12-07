from backend.app.db.client import get_supabase
from backend.app.services.shipment_checklist import build_shipment_checklist


def read_pages(query):
    offset = 0
    while True:
        rows = query.range(offset, offset + 99).execute().data
        if not rows:
            return
        yield from rows
        offset += len(rows)


def main():
    database = get_supabase()
    requirements = (
        database.table("shipment_requirements")
        .select("shipment_reference, expected_types")
        .order("shipment_reference")
    )

    shipment_count = 0
    missing_count = 0

    for shipment in read_pages(requirements):
        shipment_count += 1
        reference = shipment["shipment_reference"]
        linked = (
            database.table("shipment_documents")
            .select("document_id, documents(document_type)")
            .eq("shipment_reference", reference)
            .order("document_id")
        )
        documents = [
            {
                "shipment_reference": reference,
                "document_type": row["documents"]["document_type"],
            }
            for row in read_pages(linked)
        ]
        checklist = build_shipment_checklist(
            reference, shipment["expected_types"], documents
        )

        for item in checklist["documents"]:
            if item["status"] == "missing":
                if missing_count == 0:
                    print("Shipment | Missing document | Received")
                missing_count += 1
                print(
                    f"{reference} | {item['document_type']} | "
                    f"{checklist['received_count']} of {checklist['expected_count']}"
                )

    if shipment_count == 0:
        print("No shipments have saved requirements yet.")
    elif missing_count == 0:
        print("All shipments with saved requirements are complete.")


if __name__ == "__main__":
    main()
