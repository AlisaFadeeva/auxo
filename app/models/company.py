# app/models/company.py

from sqlalchemy import Column, Integer, String, DateTime, func
from app.database import Base


class Company(Base):
    __tablename__ = "companies"

    # ОБЯЗАТЕЛЬНО: первичный ключ
    id = Column(Integer, primary_key=True, index=True)

    # Основные поля компании
    name = Column(String, nullable=False)              # Название компании
    industry = Column(String, nullable=True)           # Отрасль
    status = Column(String, nullable=True, default="new")  # Статус (новый, в работе и т.д.)
    city = Column(String, nullable=True)
    country = Column(String, nullable=True)
    website = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # ВАЖНО: сейчас БЕЗ relationship, чтобы не было ошибок по Contact/Deal.
    # Когда всё стабильно заработает — добавим связи.
    # contacts = relationship("Contact", back_populates="company")
    # deals = relationship("Deal", back_populates="company")
