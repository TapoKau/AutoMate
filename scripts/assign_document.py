import argparse
from uuid import UUID

from postgrest.exceptions import APIError

from backend.app.db.client import get_supabase


def main():
    parser = argparse.ArgumentParser(
        description="Link a registered Auto Mate document to a shipment."
    )
    parser.add_argument("shipment_reference", help="Shipment reference, e.g. DEMO-001")
    parser.add_argument("document_id", type=UUID, help="Registered document UUID")
    args = parser.parse_args()

    reference = args.shipment_reference.strip()
    if not reference:
        parser.error("Enter a shipment reference.")

    assignment = {
        "shipment_reference": reference,
        "document_id": str(args.document_id),
    }

    try:
        get_supabase().table("shipment_documents").insert(assignment).execute()
    except APIError as error:
        if error.code == "23505":
            print(f"Already linked: {args.document_id} is filed under {reference}.")
            return
        if error.code == "23503":
            parser.exit(1, f"No registered document found for {args.document_id}.\n")
        raise

    print(f"Document linked: {args.document_id} is now filed under {reference}.")


if __name__ == "__main__":
    main()
