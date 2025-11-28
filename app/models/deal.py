# app/models/deal.py
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    contact_id = Column(Integer, ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)

    title = Column(String, nullable=False, default="Сделка")
    description = Column(String, nullable=True)

    # Воронка и стадия
    pipeline = Column(String, nullable=True, index=True)  # опт, розница, повторные и т.д.
    stage = Column(String, nullable=False, default="lead_new", index=True)

    # Лидогенерация и квалификация
    source = Column(String, nullable=True)           # сайт, чат, звонок, маркетплейс, реклама
    lead_heat = Column(String, nullable=True)        # hot / warm / cold
    lead_score = Column(Integer, nullable=True)      # числовой скоринг

    expected_amount = Column(Numeric(18, 2), nullable=True)
    currency = Column(String, default="RUB")

    last_client_activity_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    company = relationship("Company", back_populates="deals")
    contact = relationship("Contact", back_populates="deals")
    events = relationship("Event", back_populates="deal", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="deal", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="deal", cascade="all, delete-orphan")
