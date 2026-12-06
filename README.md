# Auto Mate

Auto Mate helps a finance administrator answer a filing question: **Which documents do I still need to chase for this shipment?** It registers trade and finance PDFs, links them to a shipment reference, and produces a printable Excel checklist. The walkthrough below uses fictional records.

## How it works

1. **Register a PDF.** Auto Mate validates the file, extracts its text with PyMuPDF [1], and applies rules for documents such as invoices, SARS CN2 forms and road manifests. A document with no matching rule is classified as `unknown`.
2. **Recognise a duplicate.** A SHA-256 digest identifies identical file contents [2]. Uploading a renamed copy returns the existing document ID. A new scan of the same invoice can have different bytes and a different digest.
3. **Assign the document.** The operator links its ID to a shipment reference. PostgreSQL stores the document metadata and enforces a unique shipment–document pair. The backend uses a Supabase secret key [3].
4. **Check and export.** The checklist compares the required document types with the types filed for that shipment. The Excel workbook uses a filterable table [4] so an administrator can select **Missing** and print the follow-up list.

## Local setup (Windows PowerShell)

The project has been exercised on Windows with Python 3.15.2. Run these commands from a new checkout:

```powershell
git clone https://github.com/TapoKau/AutoMate.git
cd AutoMate
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

In the local `.env`, set `SUPABASE_URL` and `SUPABASE_SECRET_KEY` from the same development project. Keep the secret key on the backend and the file out of Git. On a fresh database, apply the SQL files in [supabase/migrations](supabase/migrations) in filename order, once per migration. The first two migrations create the document register and shipment assignments. Verify access:

```powershell
python -m scripts.check_supabase
```

For the document register, the expected access check is a successful backend read and a denied anonymous read. The CLI commands below use that backend connection. To explore the basic FastAPI routes separately, run `python -m uvicorn backend.app.main:app --reload` and open `http://127.0.0.1:8000/docs`.

## Walkthrough: find a missing transporter invoice

Use a fresh demo shipment reference. Generate the synthetic invoice once, register it and use the returned ID to file it. Preserve the sample PDF between runs to exercise duplicate detection.

```powershell
python -m scripts.generate_sample_invoice
$registration = python -m scripts.register_document data/sample/sample_invoice_001.pdf | ConvertFrom-Json
$documentId = if ($registration.duplicate) { $registration.document_id } else { $registration.document.id }
python -m scripts.assign_document README-DEMO-001 $documentId
python -m scripts.shipment_checklist README-DEMO-001 --expected invoice transporter_invoice --excel data/exports/README-DEMO-001.xlsx
```

With only the invoice assigned, the expected result is **1 of 2 received**. Open the workbook and filter the **Status** column to **Missing**. The remaining row is the administrator’s follow-up:

| Shipment reference | Document type | Status |
|---|---|---|
| README-DEMO-001 | transporter_invoice | Missing |

To check the duplicate case, copy the same PDF to a different filename and register the copy. The response should contain `duplicate: true` and the original document ID.

## Verification and scope

Run `python -m pytest -q` from the repository root. The local run reported for [PR #2](https://github.com/TapoKau/AutoMate/pull/2) passed **40 tests** with two dependency deprecation warnings. The [Excel export test](backend/tests/test_checklist_export.py) reopens a generated workbook and checks both its rows and its filter range.

A **Received** entry means a document of that type was filed against the shipment. Comparing invoice amounts with clearing instructions is a separate verification task. The current workflow accepts explicit requirements through `--expected`. Saved shipment requirements and a multi-shipment follow-up report are planned extensions. Odoo and Microsoft 365 integration are future work.

## References

1. PyMuPDF (n.d.). *Text*. PDF text extraction examples. [PyMuPDF documentation](https://pymupdf.readthedocs.io/en/latest/recipes-text.html).
2. Python Software Foundation (n.d.). *hashlib — Secure hashes and message digests*. [Python documentation](https://docs.python.org/3/library/hashlib.html).
3. Supabase (n.d.). *Understanding API keys*. Publishable and backend secret keys. [Supabase documentation](https://supabase.com/docs/guides/api/api-keys).
4. openpyxl (n.d.). *Worksheet Tables*. Creating tables with headers and filters. [openpyxl documentation](https://openpyxl.readthedocs.io/en/stable/worksheet_tables.html).
