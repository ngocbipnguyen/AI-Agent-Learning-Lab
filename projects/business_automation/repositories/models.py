from sqlalchemy import (
    Column, String, Index, ForeignKey,
    Text, DateTime, func
)
from sqlalchemy.orm import relationship

from ..database import Base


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

class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(String, primary_key=True)

    owner_user_id = Column(
        String,
        ForeignKey("users.user_id"),
        nullable=True,
        index=True
    )

    idempotency_key = Column(
        String,
        unique=True,
        nullable=True,
        index=True
    )

    request_hash = Column(
        String,
        nullable=True
    )

    started_at = Column(
        DateTime,
        nullable=True
    )
    
    finished_at = Column(
        DateTime,
        nullable=True
    )


    status = Column(
        String,
        nullable=False,
        default="pending"
    )

    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    
class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True)

    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )



class ToolOperation(Base):
    __tablename__ = "tool_operations"

    operation_id = Column(String, primary_key=True)

    operation_key = Column(
        String,
        nullable=False,
        index=True
    )

    job_id = Column(
        String,
        ForeignKey("jobs.job_id"),
        nullable=False,
        index=True
    )

    tool_name = Column(String, nullable=False)

    status = Column(
        String,
        nullable=False,
        default="running"
    )

    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
