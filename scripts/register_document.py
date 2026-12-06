import argparse
import json

from backend.app.services.document_registration import (
    register_document,
)

def main():

    parser = argparse.ArgumentParser(
        description="AutoMate document registration"
    )

    parser.add_argument(
        "file_path",
        nargs="?",
        default="data/sample/sample_invoice_001.pdf",
        help="Path to the PDF document",
    )

    args = parser.parse_args()

    result = register_document(args.file_path)

    print(json.dumps(result, indent=4))

if __name__ == "__main__":
    main()
