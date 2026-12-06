import re

from backend.app.schemas.document import InvoiceData

def extract_field(pattern: str, text: str) -> str:
    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if not match:
        raise ValueError(
            f"Required invoice field not found: {pattern}"
        )

    return match.group(1).strip()

def parse_invoice(text: str) -> InvoiceData:

    invoice_data = InvoiceData(
        supplier=extract_field(
            r"^Supplier:[ \t]*(.+)$", text
        ),

        invoice_number=extract_field(
            r"^Invoice Number:[ \t]*(.+)$", text
        ),

        invoice_date=extract_field(
            r"^Invoice Date:[ \t]*(\d{4}-\d{2}-\d{2})[ \t]*$", text
        ),

        due_date=extract_field(
            r"^Due Date:[ \t]*(\d{4}-\d{2}-\d{2})[ \t]*$", text
        ),

        subtotal=extract_field(
            r"^Subtotal:[ \t]*R([\d,]+\.\d{2})[ \t]*$", text
        ).replace(",", ""),

        vat=extract_field(
            r"^VAT:[ \t]*R([\d,]+\.\d{2})[ \t]*$", text
        ).replace(",", ""),

        total=extract_field(
            r"^Total:[ \t]*R([\d,]+\.\d{2})[ \t]*$", text
        ).replace(",", ""),

        currency=extract_field(
            r"^Currency:[ \t]*([A-Z]{3})[ \t]*$", text
        ).upper()
    )

    return invoice_data