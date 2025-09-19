
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: str = Field(default="user")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    payments: List["Payment"] = Relationship(back_populates="user")

class Payment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    amount: float
    currency: str
    country: str
    description: str
    status: str = Field(default="new")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    user: Optional[User] = Relationship(back_populates="payments")
    invoices: List["Invoice"] = Relationship(back_populates="payment")

class Invoice(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    payment_id: int = Field(foreign_key="payment.id")
    file_path: Optional[str] = None
    issued_at: datetime = Field(default_factory=datetime.utcnow)

    payment: Optional[Payment] = Relationship(back_populates="invoices")


class SupportTicket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    subject: str
    status: str = Field(default="open")  # open/closed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    messages: List["SupportMessage"] = Relationship(back_populates="ticket")

class SupportMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: int = Field(foreign_key="supportticket.id")
    user_id: Optional[int] = Field(default=None)  # None=саппорт/система
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ticket: Optional[SupportTicket] = Relationship(back_populates="messages")


class Attachment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: int = Field(foreign_key="supportticket.id")
    filename: str
    file_path: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
