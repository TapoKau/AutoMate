# Auto Mate

A Python finance administration project for keeping track of shipment paperwork and preparing Excel filing checklists.

## Run

From Windows PowerShell:

```powershell
git clone https://github.com/TapoKau/AutoMate.git
cd AutoMate
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `SUPABASE_URL` and `SUPABASE_SECRET_KEY` in the local `.env`. For a fresh Supabase project, apply the files in [supabase/migrations](supabase/migrations) in filename order. Run `python -m scripts.check_supabase` to check database access.

## Shipment checklist

Register the sample invoice, file it under a new shipment reference and export the checklist:

```powershell
python -m scripts.generate_sample_invoice
$registration = python -m scripts.register_document data/sample/sample_invoice_001.pdf | ConvertFrom-Json
$documentId = if ($registration.duplicate) { $registration.document_id } else { $registration.document.id }
python -m scripts.assign_document README-DEMO-001 $documentId
python -m scripts.shipment_checklist README-DEMO-001 --expected invoice transporter_invoice --excel data/exports/README-DEMO-001.xlsx
```

Open the workbook and filter **Status** to **Missing**. For this shipment, the invoice is filed and the transporter invoice is still outstanding.

## What is connected

- PyMuPDF reads PDF text. The classifier checks for terms used on invoices, road manifests, customs worksheets and other trade documents.
- Python’s SHA-256 hash identifies a renamed copy of the same PDF. Registering it again returns the existing document ID.
- Supabase stores document details and shipment assignments. The secret key stays in the backend environment.
- openpyxl writes one row per expected document type so the finance team can filter and print the checklist.
- FastAPI exposes the application and health routes. Run `python -m uvicorn backend.app.main:app --reload` to start the local API.

## Tests

```powershell
python -m pytest -q
```

40 tests passed locally for [the shipment checklist release](https://github.com/TapoKau/AutoMate/pull/2). The Excel test opens the saved workbook and checks the rows and filter range.

## References

IBM Cloud Education Team (2024). What is workflow automation? [online] Ibm.com. Available at: https://www.ibm.com/think/topics/workflow-automation [Accessed 7 Dec. 2026].

Python Software Foundation (n.d.) *hashlib: Secure hashes and message digests*. [Python documentation](https://docs.python.org/3/library/hashlib.html).

PyMuPDF (n.d.) *Text*. [PyMuPDF documentation](https://pymupdf.readthedocs.io/en/latest/recipes-text.html).

Supabase (n.d.) *Understanding API keys*. [Supabase documentation](https://supabase.com/docs/guides/api/api-keys).

openpyxl (n.d.) *Worksheet tables*. [openpyxl documentation](https://openpyxl.readthedocs.io/en/stable/worksheet_tables.html).
