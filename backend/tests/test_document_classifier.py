import pytest

from backend.app.services.document_classifier import classify_document


@pytest.mark.parametrize(
    "text, expected",
    [
        ("TAX INVOICE", "invoice"),
        ("Transporter Invoice", "transporter_invoice"),
        ("Credit Note", "credit_note"),
        ("Proof of Delivery", "proof_of_delivery"),
        ("POD Cost List", "pod_cost_list"),
        ("Picking Slip", "picking_slip"),
        ("SARS SAD500", "sad500"),
        ("SARS CN2", "sars_cn2"),
        ("EDI Document", "edi"),
        ("Customs Worksheet", "customs_worksheet"),
        ("Shipping Instructions", "shipping_instructions"),
        ("Exit Note", "exit_note"),
        ("Road Manifest", "road_manifest"),
        ("Remittance Advice", "remittance"),
        ("Unrecognised document", "unknown"),
        ("", "unknown"),
        ("tax invoice", "invoice"),
        ("SAD500 Invoice Reference", "sad500"),
        ("Proof of\nDelivery", "proof_of_delivery"),
    ],
)
def test_document_classification(text, expected):
    assert classify_document(text).value == expected
