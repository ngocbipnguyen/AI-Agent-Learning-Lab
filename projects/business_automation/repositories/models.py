from sqlalchemy import Column, String, Index

from ..database import Base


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