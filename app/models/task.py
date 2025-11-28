# app/models/task.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.core.database import Base


class Task(Base):
    """
    Задачи для руководителя/юриста и т.п.
    Примеры:
    - позвонить клиенту
    - утвердить договор
    - посмотреть крупную зависшую сделку
    """

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    deal_id = Column(Integer, ForeignKey("deals.id", ondelete="SET NULL"), nullable=True)

    title = Column(String, nullable=False)
    description = Column(String, nullable=True)

    assignee_role = Column(String, nullable=True)   # director, owner, lawyer, cfo, ...
    assignee_name = Column(String, nullable=True)   # можно потом убрать, если будут пользователи

    status = Column(String, nullable=False, default="open")  # open / in_progress / done / cancelled
    priority = Column(String, nullable=True)                 # low / normal / high

    due_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    company = relationship("Company")
    deal = relationship("Deal", back_populates="tasks")
