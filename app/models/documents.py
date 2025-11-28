# app/models/document.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class Document(Base):
    """
    КП, договоры, счета, акты, спецификации и т.п.
    """

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    deal_id = Column(Integer, ForeignKey("deals.id", ondelete="SET NULL"), nullable=True)

    doc_type = Column(String, nullable=False)  # offer, contract, invoice, act, spec, ...
    title = Column(String, nullable=False)
    status = Column(String, nullable=False, default="draft")  # draft / sent / viewed / signed / cancelled

    file_url = Column(String, nullable=True)   # сюда позже можно подвязать реальный файл/ссылку
    meta = Column(JSON, nullable=True)         # реквизиты, суммы, доп. поля

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    company = relationship("Company")
    deal = relationship("Deal", back_populates="documents")
