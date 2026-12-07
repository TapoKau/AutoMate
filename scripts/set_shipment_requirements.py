import argparse

from backend.app.db.client import get_supabase
from backend.app.services.document_classifier import DocumentType


def main():
    parser = argparse.ArgumentParser(
        description="Save the required document types for one shipment."
    )
    parser.add_argument("shipment_reference")
    parser.add_argument(
        "document_types",
        nargs="+",
        choices=[kind.value for kind in DocumentType if kind != DocumentType.UNKNOWN],
    )
    args = parser.parse_args()
    reference = args.shipment_reference.strip()
    if not reference:
        parser.error("Enter a shipment reference.")

    types = list(dict.fromkeys(args.document_types))
    (
        get_supabase()
        .table("shipment_requirements")
        .upsert(
            {"shipment_reference": reference, "expected_types": types},
            on_conflict="shipment_reference",
        )
        .execute()
    )
    print(f"Saved requirements for {reference}: {', '.join(types)}")


if __name__ == "__main__":
    main()
