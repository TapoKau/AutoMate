"""Local, synthetic shipment filing demo. Run with Uvicorn on loopback."""
from functools import lru_cache
from html import escape

import pymupdf
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from backend.app.services.document_classifier import classify_document
from backend.app.services.shipment_checklist import build_shipment_checklist

app = FastAPI(title="Auto Mate · Shipment desk")
REFERENCE = "DEMO-001"
EXPECTED = ["invoice", "sars_cn2", "transporter_invoice"]
LABELS = {"invoice": "Invoice", "sars_cn2": "SARS CN2", "transporter_invoice": "Transporter invoice"}
COOKIE = "automate_demo_filed"


def review_status(checklist):
    if not checklist["expected_count"]:
        return "Requirements not configured"
    if checklist["received_count"] == checklist["expected_count"]:
        return "Ready for review"
    return "Awaiting documents"


@lru_cache(maxsize=1)
def sample_pdf():
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((54, 68), "AUTO MATE  /  SYNTHETIC SAMPLE", fontsize=11)
        page.insert_text((54, 136), "Transporter invoice", fontsize=28)
        page.insert_text((54, 190), "Invoice number    TR-001\nShipment              DEMO-001\nService                  Road transport\nAmount                 ZAR 1,250.00", fontsize=13, lineheight=1.8)
        return pdf.tobytes()


@app.get("/demo/sample.pdf")
def preview():
    return Response(sample_pdf(), media_type="application/pdf", headers={
        "Content-Disposition": 'inline; filename="TR-001.pdf"'
    })


STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f4f4ed;color:#192f2a;font:16px/1.5 "DM Sans","Segoe UI",sans-serif}
header{background:#112e29;color:#fff;padding:16px max(5vw,20px);display:flex;align-items:center;justify-content:space-between}
.brand{font-size:22px;letter-spacing:-1px;font-weight:750}.mark{display:inline-block;background:#c9ef98;color:#183c2d;border-radius:9px;padding:1px 9px;margin-right:8px}
main{max-width:1130px;margin:38px auto;padding:0 24px}h1,h2,h3,p{margin:0}h1{font-size:clamp(36px,5vw,58px);letter-spacing:-.06em;line-height:1.1}h2{font-size:22px;letter-spacing:-.035em}
.top,.line,.doc,.actions{display:flex;align-items:center;justify-content:space-between;gap:14px}.top{margin-bottom:26px}.sub,small{color:#53695e}
.grid{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(260px,1fr);gap:20px}.card{background:#fff;border:1px solid #d5ded4;border-radius:16px;padding:24px;margin-bottom:18px}
.hero{background:#193d34;color:white}.hero small{color:#c4d9cd}.hero h2{font-size:32px}.bar{height:8px;background:#446457;border-radius:4px;margin:18px 0 8px;overflow:hidden}.bar span{display:block;height:100%;background:#c5ec92}
.doc{border-top:1px solid #dfe6dd;padding:16px 0}.doc:last-child{padding-bottom:0}.card h2+.doc{margin-top:16px}
.tag{font-size:13px;font-weight:650;border-radius:20px;padding:4px 11px}.received{background:#e0f0de;color:#24532f}.missing{background:#fff0ca;color:#754600}
.paper{border-left:3px solid #73945c;background:#f3f5ee;padding:16px;margin:16px 0}.paper strong,.paper small{display:block}.actions{flex-wrap:wrap;justify-content:flex-start}
button,a{font:inherit}button{cursor:pointer}.primary,.plain{border-radius:8px;padding:9px 14px;font-weight:650}.primary{color:white;background:#1b503f;border:1px solid #1b503f}.plain{background:transparent;color:#294b3c;border:1px solid #adbaae}
a{color:#265741;text-underline-offset:3px}.note{background:#ecf6dc;border-left:4px solid #507c36;padding:12px 16px;margin-bottom:18px}.minor{margin-top:14px}footer{display:flex;align-items:center;justify-content:space-between;gap:10px}
@media(max-width:720px){main{margin:24px auto;padding:0 14px}.grid{grid-template-columns:1fr;gap:0}.card{padding:18px}.top{flex-wrap:wrap}}
@media print{body{background:white}.actions,button,footer,.note{display:none}.grid{display:block}.card{break-inside:avoid}.hero,header{background:white;color:black}.hero small{color:black}main{margin:12px auto}}
"""


@app.get("/", response_class=HTMLResponse)
def desk(request: Request):
    filed = request.cookies.get(COOKIE) == "1"
    kinds = EXPECTED if filed else EXPECTED[:2]
    documents = [{"shipment_reference": REFERENCE, "document_type": kind} for kind in kinds]
    check = build_shipment_checklist(REFERENCE, EXPECTED, documents)
    count, total = check["received_count"], check["expected_count"]
    rows = "".join(
        f'<div class="doc"><strong>{escape(LABELS[row["document_type"]])}</strong>'
        f'<span class="tag {row["status"]}">{row["status"].title()}</span></div>'
        for row in check["documents"]
    )
    notices = {"filed": "TR-001.pdf filed under DEMO-001.", "duplicate": "Already filed. The checklist still counts this document once."}
    message = notices.get(request.query_params.get("event")) if filed else None
    notice = f'<p class="note" role="status">{message}</p>' if message else ""
    next_step = "Send the complete pack to a designated reviewer." if filed else "Check the transporter invoice and file it under DEMO-001."
    activity = "TR-001.pdf classified as a transporter invoice and filed." if filed else "Invoice and SARS CN2 linked. Transporter invoice outstanding."
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shipment desk · Auto Mate</title><style>{STYLE}</style>
<header><span class="brand"><span class="mark" aria-hidden="true">A</span>Auto Mate</span><span>Synthetic workspace</span></header>
<main><div class="top"><div><h1>Shipment desk</h1><p class="sub">Export documentation</p></div><button class="plain" onclick="window.print()">Print checklist</button></div>
{notice}<div class="grid"><section><div class="card hero"><div class="line"><small>Shipment reference</small><small>Pack status</small></div>
<div class="line"><h2>{REFERENCE}</h2><b>{review_status(check)}</b></div><div class="bar"><span style="width:{100*count/total:.1f}%"></span></div><small>{count} of {total} required documents received</small></div>
<div class="card"><h2>Document checklist</h2>{rows}</div></section>
<aside><div class="card"><h2>{'Review handoff' if filed else 'Attachment to file'}</h2><p class="sub">{next_step}</p>
<div class="paper"><strong>TR-001.pdf</strong><small>Shipment DEMO-001 · Sample PDF</small></div>
<div class="actions"><form action="/demo/file" method="post"><button class="primary">{'Check duplicate' if filed else 'File attachment'}</button></form>
<a href="/demo/sample.pdf" target="_blank" rel="noopener">Preview PDF</a></div></div>
<div class="card"><h2>Latest activity</h2><p class="minor">{activity}</p></div></aside></div>
<footer><small>Demo progress is saved in this browser.</small><form method="post" action="/demo/reset"><button class="plain">Reset demo</button></form></footer></main></html>"""


@app.post("/demo/file")
def file_sample(request: Request):
    with pymupdf.open(stream=sample_pdf(), filetype="pdf") as pdf:
        kind = classify_document(pdf[0].get_text()).value
    if kind != "transporter_invoice":
        return Response("Sample requires classification review.", status_code=422)
    event = "duplicate" if request.cookies.get(COOKIE) == "1" else "filed"
    response = RedirectResponse(f"/?event={event}", status_code=303)
    response.set_cookie(COOKIE, "1", httponly=True, samesite="strict")
    return response


@app.post("/demo/reset")
def reset():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(COOKIE)
    return response
