from backend.app.services.shipment_checklist import build_shipment_checklist


def test_shipment_checklist_flags_missing_transporter_invoice():
    expected = ["invoice", "sad500", "road_manifest", "transporter_invoice"]
    documents = [
        {"shipment_reference": "DEMO-001", "document_type": kind}
        for kind in expected[:3]
    ]

    # A renamed copy was matched to the same registered invoice.
    documents.append(documents[0].copy())

    # Another shipment has a transporter invoice of its own.
    documents.append({
        "shipment_reference": "DEMO-002",
        "document_type": "transporter_invoice",
    })

    result = build_shipment_checklist("DEMO-001", expected, documents)

    assert result["received_count"] == 3
    assert result["expected_count"] == 4
    assert result["documents"] == [
        {"document_type": "invoice", "status": "received"},
        {"document_type": "sad500", "status": "received"},
        {"document_type": "road_manifest", "status": "received"},
        {"document_type": "transporter_invoice", "status": "missing"},
    ]


def test_custom_requirements_for_a_shipment_with_no_documents():
    result = build_shipment_checklist("DEMO-003", ["sars_cn2", "exit_note"], [])

    assert result["expected_count"] == 2
    assert result["received_count"] == 0
    assert all(row["status"] == "missing" for row in result["documents"])
