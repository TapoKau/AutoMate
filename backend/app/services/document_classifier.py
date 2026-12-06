import re
from enum import Enum

class DocumentType(str, Enum):
    INVOICE = "invoice"
    TRANSPORTER_INVOICE = "transporter_invoice"
    CREDIT_NOTE = "credit_note"
    PROOF_OF_DELIVERY = "proof_of_delivery"
    POD_COST_LIST = "pod_cost_list"
    PICKING_SLIP = "picking_slip"
    SAD500 = "sad500"
    SARS_CN2 = "sars_cn2"
    EDI = "edi"
    CUSTOMS_WORKSHEET = "customs_worksheet"
    SHIPPING_INSTRUCTIONS = "shipping_instructions"
    EXIT_NOTE = "exit_note"
    ROAD_MANIFEST = "road_manifest"
    REMITTANCE = "remittance"
    UNKNOWN = "unknown"

CLASSIFICATION_RULES = [
    (DocumentType.SAD500, r"\bsad[\s-]*500\b"),
    (DocumentType.SARS_CN2, r"\bcn[\s-]*2\b"),
    (DocumentType.CUSTOMS_WORKSHEET, r"\bcustoms worksheet\b"),
    (DocumentType.SHIPPING_INSTRUCTIONS, r"\bshipping instructions\b"),
    (DocumentType.ROAD_MANIFEST, r"\broad manifest\b"),
    (DocumentType.EXIT_NOTE, r"\bexit note\b"),
    (DocumentType.TRANSPORTER_INVOICE, r"\b(?:transporter|transport|freight) invoice\b"),
    (DocumentType.CREDIT_NOTE, r"\bcredit note\b"),
    (DocumentType.POD_COST_LIST, r"\b(?:pod cost list|pallet cost list)\b"),
    (DocumentType.PROOF_OF_DELIVERY, r"\bproof of delivery\b"),
    (DocumentType.PICKING_SLIP, r"\bpicking slip\b"),
    (DocumentType.REMITTANCE, r"\bremittance advice\b"),
    (DocumentType.EDI, r"\b(?:electronic data interchange|edi)\b"),
    (DocumentType.INVOICE, r"\b(?:tax invoice|invoice)\b"),
]

def classify_document(text: str) -> DocumentType:
    if not text or not text.strip():
        return DocumentType.UNKNOWN

    normalized_text = re.sub(r"\s+", " ", text.casefold()).strip()

    for document_type, pattern in CLASSIFICATION_RULES:
        if re.search(pattern, normalized_text):
            return document_type

    return DocumentType.UNKNOWN
