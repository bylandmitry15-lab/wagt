
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from .. import models, schemas
from ..database import get_session
from ..deps import current_user

router = APIRouter(prefix="/api/payments", tags=["payments"])

@router.post("/", response_model=schemas.PaymentRead)
def create_payment(payment_in: schemas.PaymentCreate, db: Session = Depends(get_session), user=Depends(current_user)):
    payment = models.Payment(user_id=user.id, **payment_in.dict())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

@router.get("/", response_model=list[schemas.PaymentRead])
def list_payments(db: Session = Depends(get_session), user=Depends(current_user)):
    payments = db.exec(select(models.Payment).where(models.Payment.user_id == user.id).order_by(models.Payment.id.desc())).all()
    return payments

@router.get("/{payment_id}", response_model=schemas.PaymentRead)
def get_payment(payment_id: int, db: Session = Depends(get_session), user=Depends(current_user)):
    payment = db.get(models.Payment, payment_id)
    if not payment or payment.user_id != user.id:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment
