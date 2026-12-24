from sqlalchemy import Column, String, Index

from ..database import Base
from sqlalchemy import Column, String, Index, ForeignKey
from sqlalchemy.orm import relationship


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False)

    tickets = relationship(
        "Ticket",
        back_populates="customer"
    )

class Ticket(Base):
    __tablename__ = "tickets"

    __table_args__ = (
        Index("ix_tickets_owner_email", "owner_email"),
    )

    ticket_id = Column(String, primary_key=True)
    department = Column(String, nullable=False)
    email = Column(String, nullable=False)
    owner_email = Column(String, nullable=False)
    status = Column(String, nullable=False)
    priority = Column(String, nullable=False, default="normal")
    customer_id = Column(
        String,
        ForeignKey("customers.customer_id"),
        nullable=False
    )
    customer = relationship(
        "Customer",
        back_populates="tickets"
    )