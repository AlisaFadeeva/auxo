# app/services/lead_service.py
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app import models


class LeadIntakeData:
    """
    Простая структура для входящего лида.
    Потом можно заменить на Pydantic-схему, если нужно.
    """
    def __init__(
        self,
        company_name: Optional[str] = None,
        contact_name: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        message: Optional[str] = None,
        source: Optional[str] = None,
        expected_amount: Optional[float] = None,
    ):
        self.company_name = company_name
        self.contact_name = contact_name
        self.phone = phone
        self.email = email
        self.message = message
        self.source = source
        self.expected_amount = expected_amount


def auto_qualify_lead(expected_amount: Optional[float], source: Optional[str]) -> tuple[str, int]:
    """
    Простейшая автоквалификация: выставляем lead_heat и lead_score.
    Потом можно усложнить под реальные правила.
    """
    score = 0

    if expected_amount:
        if expected_amount >= 1_000_000:
            score += 4
        elif expected_amount >= 300_000:
            score += 2
        else:
            score += 1

    if source in ("referral", "partner", "recommendation"):
        score += 3
    elif source in ("site", "landing", "chat"):
        score += 2
    elif source in ("cold_ads", "unknown"):
        score += 1

    if score >= 5:
        heat = "hot"
    elif score >= 3:
        heat = "warm"
    else:
        heat = "cold"

    return heat, score


def auto_assign_pipeline(expected_amount: Optional[float]) -> str:
    """
    Простейшее распределение по воронкам.
    """
    if expected_amount and expected_amount >= 1_000_000:
        return "b2b_opt"
    elif expected_amount and expected_amount >= 100_000:
        return "b2b_smb"
    else:
        return "b2c_roznica"


def create_lead(db: Session, data: LeadIntakeData) -> models.Deal:
    """
    Создание лида/сделки + компании/контакта (если нужно) + событий и задач.
    Это фундамент твоего "цифрового офиса" по входящим заявкам.
    """

    # 1. Ищем или создаём компанию
    company: Optional[models.Company] = None

    if data.company_name:
        company = (
            db.query(models.Company)
            .filter(models.Company.name == data.company_name)
            .first()
        )
    if not company:
        company = models.Company(name=data.company_name or "Клиент без названия")
        db.add(company)
        db.flush()  # чтобы получить company.id

    # 2. Создаём контакт (очень упрощённо)
    contact = None
    if data.contact_name or data.email or data.phone:
        contact = models.Contact(
            company_id=company.id,
            name=data.contact_name or "Контакт",
            email=data.email,
            phone=data.phone,
            notes=data.message,
        )
        db.add(contact)
        db.flush()

    # 3. Автоквалификация
    lead_heat, lead_score = auto_qualify_lead(
        expected_amount=data.expected_amount,
        source=data.source,
    )
    pipeline = auto_assign_pipeline(data.expected_amount)

    # 4. Создаём сделку
    deal = models.Deal(
        company_id=company.id,
        contact_id=contact.id if contact else None,
        title=f"Лид: {company.name}",
        description=data.message,
        source=data.source,
        expected_amount=data.expected_amount,
        pipeline=pipeline,
        lead_heat=lead_heat,
        lead_score=lead_score,
        stage="lead_new",
    )
    db.add(deal)
    db.flush()

    # 5. Событие: лид создан
    created_event = models.Event(
        company_id=company.id,
        deal_id=deal.id,
        event_type="lead_created",
        description="Лид создан через intake",
        payload={
            "source": data.source,
            "expected_amount": data.expected_amount,
        },
    )
    db.add(created_event)

    # 6. Событие: лид квалифицирован
    qualified_event = models.Event(
        company_id=company.id,
        deal_id=deal.id,
        event_type="lead_qualified",
        description=f"Квалификация: {lead_heat}, score={lead_score}",
        payload={
            "lead_heat": lead_heat,
            "lead_score": lead_score,
        },
    )
    db.add(qualified_event)

    # 7. Создание задачи на первый контакт для руководителя
    due = datetime.utcnow() + timedelta(days=1 if lead_heat == "hot" else 3)

    task = models.Task(
        company_id=company.id,
        deal_id=deal.id,
        title="Первичный контакт с новым лидом",
        description="Новый лид. Нужен первый контакт (звонок/созвон/демо).",
        assignee_role="director",   # можно менять на owner/руководителя отдела продаж
        status="open",
        priority="high" if lead_heat == "hot" else "normal",
        due_at=due,
    )
    db.add(task)

    db.commit()
    db.refresh(deal)
    return deal
