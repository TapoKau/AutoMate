from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo


def export_shipment_checklist(checklist, output_path):
    path = Path(output_path)
    if path.suffix.lower() != ".xlsx":
        raise ValueError("Choose an output filename ending in .xlsx")

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Shipment checklist"
    sheet.append(["Shipment reference", "Document type", "Status"])

    for item in checklist["documents"]:
        sheet.append([
            checklist["shipment_reference"],
            item["document_type"],
            item["status"].capitalize(),
        ])
        # Store references as literal text, including ones beginning with "=".
        sheet.cell(sheet.max_row, 1).data_type = "s"

        if item["status"] == "missing":
            cell = sheet.cell(sheet.max_row, 3)
            cell.font = Font(bold=True, color="9C0006")
            cell.fill = PatternFill(fill_type="solid", fgColor="FFC7CE")

    table = Table(displayName="ShipmentChecklist", ref=sheet.dimensions)
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showRowStripes=True,
        showColumnStripes=False,
    )
    sheet.add_table(table)
    sheet.freeze_panes = "A2"
    sheet.column_dimensions["A"].width = 24
    sheet.column_dimensions["B"].width = 28
    sheet.column_dimensions["C"].width = 16
    sheet.print_title_rows = "1:1"
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0

    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
    return path
