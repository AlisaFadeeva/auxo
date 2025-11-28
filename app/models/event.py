# app/models/event.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON

from sqlalchemy.orm import relationship

from app.core.database import Base


class Event(Base):
    """
    Любое значимое событие:
    - лид создан
    - лид обогащён
    - отправлено КП
    - открыто письмо
    - оплачен счёт
    - создан тикет
    и т.п.
    """

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    deal_id = Column(Integer, ForeignKey("deals.id", ondelete="SET NULL"), nullable=True)

    event_type = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    payload = Column(JSON, nullable=True)  # любые доп. данные

    created_at = Column(DateTime, default=datetime.utcnow)

    deal = relationship("Deal", back_populates="events")
    company = relationship("Company")
