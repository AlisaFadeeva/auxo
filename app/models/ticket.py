# app/models/ticket.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Ticket(Base):
    """
    Обращения в поддержку / сервис:
    - вопрос
    - жалоба
    - запрос статуса
    """

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    contact_id = Column(Integer, ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)

    subject = Column(String, nullable=False)
    status = Column(String, nullable=False, default="open")      # open / in_progress / solved / closed
    priority = Column(String, nullable=True)                     # low / normal / high
    channel = Column(String, nullable=True)                      # email / telegram / phone / site / marketplace

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    company = relationship("Company", back_populates="tickets")
    contact = relationship("Contact", back_populates="tickets")
