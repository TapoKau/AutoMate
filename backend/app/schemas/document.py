from datetime import date
from decimal import Decimal

from pydantic import BaseModel

class InvoiceData(BaseModel):
    supplier: str
    invoice_number: str
    invoice_date: date
    due_date: date
    subtotal: Decimal
    vat: Decimal
    total: Decimal
    currency: str