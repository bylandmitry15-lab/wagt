
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime
import os

from .. import models, schemas
from ..database import get_session
from ..deps import current_user

FILES_DIR = Path(os.getenv("FILES_DIR", "/app/files"))
FILES_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/api/invoices", tags=["invoices"])

def _gen_invoice_pdf(invoice_id: int, payment: models.Payment) -> Path:
    filename = FILES_DIR / f"invoice_{invoice_id}.pdf"
    c = canvas.Canvas(str(filename), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(30*mm, (height-20*mm), "Invoice")
    c.setFont("Helvetica", 10)
    c.drawString(30*mm, (height-28*mm), f"Invoice ID: {invoice_id}")
    c.drawString(30*mm, (height-34*mm), f"Payment ID: {payment.id}")
    c.drawString(30*mm, (height-40*mm), f"Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")

    # Payment info
    y = height - 60*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(30*mm, y, "Details:")
    c.setFont("Helvetica", 11)
    y -= 8*mm
    c.drawString(30*mm, y, f"Amount: {payment.amount} {payment.currency}")
    y -= 6*mm
    c.drawString(30*mm, y, f"Country: {payment.country}")
    y -= 6*mm
    c.drawString(30*mm, y, f"Status: {payment.status}")
    y -= 8*mm
    c.drawString(30*mm, y, "Description:")
    y -= 6*mm
    for line in (payment.description or "").splitlines():
        c.drawString(30*mm, y, line[:100])
        y -= 6*mm

    c.showPage()
    c.save()
    return filename

@router.post("/{payment_id}/invoice", response_model=schemas.InvoiceRead)
def create_invoice(payment_id: int, db: Session = Depends(get_session), user=Depends(current_user)):
    payment = db.get(models.Payment, payment_id)
    if not payment or payment.user_id != user.id:
        raise HTTPException(status_code=404, detail="Payment not found")
    invoice = models.Invoice(payment_id=payment.id)
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    # Generate PDF
    pdf_path = _gen_invoice_pdf(invoice.id, payment)
    invoice.file_path = str(pdf_path)
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice

@router.get("/{invoice_id}/pdf")
def download_invoice(invoice_id: int, db: Session = Depends(get_session), user=Depends(current_user)):
    invoice = db.get(models.Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    payment = db.get(models.Payment, invoice.payment_id)
    if not payment or payment.user_id != user.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    if not invoice.file_path or not os.path.exists(invoice.file_path):
        raise HTTPException(status_code=404, detail="File missing")
    return FileResponse(invoice.file_path, media_type="application/pdf", filename=f"invoice_{invoice.id}.pdf")
