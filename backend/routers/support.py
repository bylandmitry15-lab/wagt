from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlmodel import Session, select
from .. import models, schemas
from ..database import get_session
from ..notify import notify_email, notify_telegram
from ..deps import current_user

router = APIRouter(prefix="/api/support", tags=["support"])

@router.post("/tickets", response_model=schemas.TicketRead)
def create_ticket(payload: schemas.TicketCreate, db: Session = Depends(get_session), user=Depends(current_user)):
    t = models.SupportTicket(user_id=user.id, subject=payload.subject)
    db.add(t)
    db.commit()
    db.refresh(t)
    m = models.SupportMessage(ticket_id=t.id, user_id=user.id, message=payload.message)
    db.add(m)
    db.commit()
    return t

@router.get("/tickets", response_model=list[schemas.TicketRead])
def list_tickets(db: Session = Depends(get_session), user=Depends(current_user)):
    rows = db.exec(select(models.SupportTicket).where(models.SupportTicket.user_id == user.id).order_by(models.SupportTicket.id.desc())).all()
    return rows

@router.get("/tickets/{ticket_id}", response_model=schemas.TicketDetail)
def ticket_detail(ticket_id: int, db: Session = Depends(get_session), user=Depends(current_user)):
    t = db.get(models.SupportTicket, ticket_id)
    if not t or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    msgs = db.exec(select(models.SupportMessage).where(models.SupportMessage.ticket_id == t.id).order_by(models.SupportMessage.id.asc())).all()
    return schemas.TicketDetail(id=t.id, subject=t.subject, status=t.status, created_at=t.created_at,
                                messages=[schemas.MessageRead.model_validate(m) for m in msgs])

@router.post("/tickets/{ticket_id}/messages", response_model=schemas.MessageRead)
def add_message(ticket_id: int, payload: schemas.MessageCreate, db: Session = Depends(get_session), user=Depends(current_user)):
    t = db.get(models.SupportTicket, ticket_id)
    if not t or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    msg = models.SupportMessage(ticket_id=t.id, user_id=user.id, message=payload.message)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


@router.post("/tickets/{ticket_id}/attachments")
def upload_attachment(ticket_id: int, file: UploadFile = File(...), db: Session = Depends(get_session), user=Depends(current_user)):
    t = db.get(models.SupportTicket, ticket_id)
    if not t or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    import os
    from pathlib import Path
    files_dir = Path(os.getenv("FILES_DIR", "/app/files"))
    files_dir.mkdir(parents=True, exist_ok=True)
    save_path = files_dir / f"ticket_{ticket_id}_{file.filename}"
    with open(save_path, "wb") as f:
        f.write(file.file.read())
    att = models.Attachment(ticket_id=t.id, filename=file.filename, file_path=str(save_path))
    db.add(att); db.commit()
    notify_telegram(f"New attachment in ticket #{ticket_id}: {file.filename}")
    return {"ok": True, "id": att.id, "filename": att.filename}

@router.post("/tickets/{ticket_id}/notify")
def notify_ticket(ticket_id: int, db: Session = Depends(get_session), user=Depends(current_user)):
    t = db.get(models.SupportTicket, ticket_id)
    if not t or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    notify_email("Новое сообщение в тикете", f"Тикет #{t.id} от {user.email}", os.getenv("SUPPORT_EMAIL",""))
    notify_telegram(f"New message in ticket #{t.id} from {user.email}")
    return {"ok": True}
