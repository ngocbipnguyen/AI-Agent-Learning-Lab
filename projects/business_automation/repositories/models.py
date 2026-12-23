from sqlalchemy import Column, String

from ..database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id = Column(String, primary_key=True)
    department = Column(String, nullable=False)
    email = Column(String, nullable=False)
    owner_email = Column(String, nullable=False)
    status = Column(String, nullable=False)
    priority = Column(String, nullable=False, default="normal")