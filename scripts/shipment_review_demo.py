"""Replay a synthetic shipment in the browser without a database connection."""
from html import escape

import pymupdf
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from backend.app.services.document_classifier import classify_document
from backend.app.services.shipment_checklist import build_shipment_checklist

app = FastAPI(title="Auto Mate demo")
REFERENCE = "DEMO-001"
EXPECTED = ["invoice", "sars_cn2", "transporter_invoice"]
LABELS = {"invoice": "Invoice", "sars_cn2": "SARS CN2", "transporter_invoice": "Transporter invoice"}


def review_status(checklist):
    if not checklist["expected_count"]:
        return "Requirements not configured"
    if checklist["received_count"] == checklist["expected_count"]:
        return "Ready for review"
    return "Awaiting documents"


def sample_type():
    with pymupdf.open() as sample:
        page = sample.new_page()
        page.insert_text((72, 72), "TRANSPORTER INVOICE\nSynthetic shipment DEMO-001")
        pdf = sample.tobytes()
    with pymupdf.open(stream=pdf, filetype="pdf") as reopened:
        return classify_document(reopened[0].get_text()).value


def screen(types, action):
    documents = [{"shipment_reference": REFERENCE, "document_type": kind} for kind in types]
    checklist = build_shipment_checklist(REFERENCE, EXPECTED, documents)
    rows = "".join(
        f"<tr><th>{escape(LABELS[item['document_type']])}</th>"
        f"<td class='{item['status']}'>{item['status'].title()}</td></tr>"
        for item in checklist["documents"]
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Auto Mate · Shipment review</title><style>
*{{box-sizing:border-box}} body{{margin:0;background:#edf2ef;color:#18332b;font:18px/1.55 'Segoe UI',sans-serif}}
main{{max-width:700px;margin:7vh auto;background:white;border-top:6px solid #21604d;padding:clamp(20px,5vw,48px)}}
header{{display:flex;justify-content:space-between;gap:10px;color:#45645a}}
h1{{font-size:clamp(32px,6vw,52px);line-height:1.12;margin-bottom:8px}}
p{{margin:4px 0 24px}}table{{border-collapse:collapse;width:100%;margin:24px 0}}
td,th{{padding:12px 0;border-bottom:1px solid #dce4df}}th{{text-align:left}}td{{text-align:right}}
.missing{{color:#93421b}}.received{{color:#21604d}}
button,a{{background:#195440;color:white;border:0;padding:12px 20px;font:inherit;border-radius:6px;cursor:pointer;text-decoration:none}}
</style><main><header><strong>Auto Mate</strong><span>Synthetic demo</span></header>
<h1>{review_status(checklist)}</h1><p>{REFERENCE} · {checklist['received_count']} of {checklist['expected_count']} received</p>
<table aria-label="Shipment documents">{rows}</table>{action}</main></html>"""


@app.get("/", response_class=HTMLResponse)
def start():
    return screen(EXPECTED[:2], '<form method="post" action="/demo/file"><button>File sample transporter invoice</button></form>')


@app.post("/demo/file", response_class=HTMLResponse)
def file_sample():
    return screen([*EXPECTED[:2], sample_type()], '<a href="/">Replay demo</a>')
