
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: str
    created_at: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class PaymentCreate(BaseModel):
    amount: float
    currency: str
    country: str
    description: str

class PaymentRead(BaseModel):
    id: int
    amount: float
    currency: str
    country: str
    description: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class InvoiceRead(BaseModel):
    id: int
    payment_id: int
    file_path: Optional[str]
    issued_at: datetime
    class Config:
        from_attributes = True


class TicketCreate(BaseModel):
    subject: str
    message: str

class TicketRead(BaseModel):
    id: int
    subject: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    message: str

class MessageRead(BaseModel):
    id: int
    user_id: Optional[int]
    message: str
    created_at: datetime
    class Config:
        from_attributes = True

class TicketDetail(BaseModel):
    id: int
    subject: str
    status: str
    created_at: datetime
    messages: list[MessageRead]
    class Config:
        from_attributes = True
