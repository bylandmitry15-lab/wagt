from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from .. import models, schemas
from ..database import get_session
from ..notify import notify_email, notify_telegram
from ..deps import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/payments", response_model=list[schemas.PaymentRead])
def all_payments(db: Session = Depends(get_session), admin=Depends(require_admin)):
    rows = db.exec(select(models.Payment).order_by(models.Payment.id.desc())).all()
    return rows

@router.patch("/payments/{payment_id}/status", response_model=schemas.PaymentRead)
def set_status(payment_id: int, status: str, db: Session = Depends(get_session), admin=Depends(require_admin)):
    p = db.get(models.Payment, payment_id)
    if not p:
        raise HTTPException(status_code=404, detail="Payment not found")
    if status not in ["new", "processing", "paid", "rejected"]:
        raise HTTPException(status_code=400, detail="Bad status")
    p.status = status
    db.add(p)
    db.commit()
    db.refresh(p)
    # Notify user (if email known)
    user = db.get(models.User, p.user_id)
    if user:
        notify_email("Статус платежа обновлён", f"Платёж #{p.id} теперь: {p.status}", user.email)
    notify_telegram(f"Payment #{p.id} status -> {p.status}")
    return p

@router.get("/tickets", response_model=list[schemas.TicketRead])
def all_tickets(db: Session = Depends(get_session), admin=Depends(require_admin)):
    rows = db.exec(select(models.SupportTicket).order_by(models.SupportTicket.id.desc())).all()
    return rows

@router.post("/tickets/{ticket_id}/reply", response_model=schemas.MessageRead)
def reply_ticket(ticket_id: int, payload: schemas.MessageCreate, db: Session = Depends(get_session), admin=Depends(require_admin)):
    t = db.get(models.SupportTicket, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket not found")
    msg = models.SupportMessage(ticket_id=t.id, user_id=None, message=payload.message)  # None = саппорт
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


from fastapi.responses import StreamingResponse
from datetime import datetime
import csv, io
from openpyxl import Workbook

@router.get("/payments/export.csv")
def export_csv(status: str | None = None, date_from: str | None = None, date_to: str | None = None, db: Session = Depends(get_session), admin=Depends(require_admin)):
    query = select(models.Payment)
    if status:
        query = query.where(models.Payment.status == status)
    if date_from:
        query = query.where(models.Payment.created_at >= date_from)
    if date_to:
        query = query.where(models.Payment.created_at <= date_to)
    rows = db.exec(query.order_by(models.Payment.id.asc())).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id","user_id","amount","currency","country","status","created_at","description"])
    for r in rows:
        w.writerow([r.id, r.user_id, r.amount, r.currency, r.country, r.status, r.created_at.isoformat(), r.description])
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers={
        "Content-Disposition": f"attachment; filename=payments_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    })

@router.get("/payments/export.xlsx")
def export_xlsx(status: str | None = None, date_from: str | None = None, date_to: str | None = None, db: Session = Depends(get_session), admin=Depends(require_admin)):
    query = select(models.Payment)
    if status:
        query = query.where(models.Payment.status == status)
    if date_from:
        query = query.where(models.Payment.created_at >= date_from)
    if date_to:
        query = query.where(models.Payment.created_at <= date_to)
    rows = db.exec(query.order_by(models.Payment.id.asc())).all()
    wb = Workbook()
    ws = wb.active
    ws.append(["id","user_id","amount","currency","country","status","created_at","description"])
    for r in rows:
        ws.append([r.id, r.user_id, r.amount, r.currency, r.country, r.status, r.created_at.isoformat(), r.description])
    bio = io.BytesIO()
    wb.save(bio); bio.seek(0)
    return StreamingResponse(bio, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={
        "Content-Disposition": f"attachment; filename=payments_{datetime.utcnow().strftime('%Y%m%d')}.xlsx"
    })
