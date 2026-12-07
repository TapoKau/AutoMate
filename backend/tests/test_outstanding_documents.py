from unittest.mock import Mock

from scripts import outstanding_documents as report


def test_report_lists_only_outstanding_documents(monkeypatch, capsys):
    database = Mock()
    monkeypatch.setattr(report, "get_supabase", lambda: database)

    requirements = database.table("shipment_requirements").select().order()
    expected = ["invoice", "transporter_invoice"]
    requirements.range.return_value.execute.side_effect = [
        Mock(data=[
            {"shipment_reference": ref, "expected_types": expected}
            for ref in ["EMPTY", "PARTIAL", "COMPLETE"]
        ]),
        Mock(data=[]),
    ]

    linked = database.table("shipment_documents").select()
    received = {
        "EMPTY": [],
        "PARTIAL": ["invoice"],
        "COMPLETE": ["invoice", "transporter_invoice"],
    }

    def filter_shipment(column, reference):
        assert column == "shipment_reference"
        query = Mock()
        rows = [
            {"documents": {"document_type": kind}}
            for kind in received[reference]
        ]
        pages = [Mock(data=rows), Mock(data=[])] if rows else [Mock(data=[])]
        query.order.return_value.range.return_value.execute.side_effect = pages
        return query

    linked.eq.side_effect = filter_shipment
    report.main()

    assert capsys.readouterr().out.splitlines() == [
        "Shipment | Missing document | Received",
        "EMPTY | invoice | 0 of 2",
        "EMPTY | transporter_invoice | 0 of 2",
        "PARTIAL | transporter_invoice | 1 of 2",
    ]
