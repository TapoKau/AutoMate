from pathlib import Path

import pymupdf

OUTPUT_DIR = Path("data/sample")

def generate_invoice():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    file_path = OUTPUT_DIR / "sample_invoice_001.pdf"

    with pymupdf.open() as document:
        page = document.new_page()

        invoice_text = """
TAX INVOICE

Supplier: Demo Imports (Pty) Ltd
Customer: Example Retail (Pty) Ltd

Invoice Number: INV-2026-001
Invoice Date: 2026-12-04
Due Date: 2027-01-03

Description: Imported merchandise
Quantity: 100
Unit Price: R100.00

Subtotal: R10000.00
VAT: R1500.00
Total: R11500.00

Currency: ZAR

SYNTHETIC DOCUMENT - FOR TESTING ONLY
"""

        page.insert_text(
            (50, 50),
            invoice_text,
            fontsize=12
        )

        document.save(str(file_path))

    print(f"Invoice generated: {file_path}")

if __name__ == "__main__":
    generate_invoice()