from backend.app.services.pdf_extractor import extract_pdf_text
from backend.app.services.invoice_parser import parse_invoice

def main():

    file_path = "data/sample/sample_invoice_001.pdf"

    print("AutoMate Document Processing")
    print("-" * 40)

    raw_text = extract_pdf_text(file_path)

    invoice = parse_invoice(raw_text)

    print(invoice.model_dump_json(indent=4))

if __name__ == "__main__":
    main()