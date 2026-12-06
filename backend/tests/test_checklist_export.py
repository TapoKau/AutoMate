from openpyxl import load_workbook

from backend.app.services.checklist_export import export_shipment_checklist
from backend.app.services.shipment_checklist import build_shipment_checklist


def test_exported_workbook_shows_missing_transporter_invoice(tmp_path):
    reference = "DEMO-001"
    expected = ["invoice", "sars_cn2", "transporter_invoice"]
    received = [
        {"shipment_reference": reference, "document_type": "invoice"},
        {"shipment_reference": reference, "document_type": "sars_cn2"},
    ]
    checklist = build_shipment_checklist(reference, expected, received)
    path = tmp_path / "exports" / "DEMO-001.xlsx"

    export_shipment_checklist(checklist, path)

    workbook = load_workbook(path)
    try:
        sheet = workbook["Shipment checklist"]
        assert list(sheet.values) == [
            ("Shipment reference", "Document type", "Status"),
            ("DEMO-001", "invoice", "Received"),
            ("DEMO-001", "sars_cn2", "Received"),
            ("DEMO-001", "transporter_invoice", "Missing"),
        ]

        # The Excel filter should cover every row, including the missing item.
        table = sheet.tables["ShipmentChecklist"]
        assert table.autoFilter.ref == "A1:C4"
    finally:
        workbook.close()
