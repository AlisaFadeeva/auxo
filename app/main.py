# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List

from app.core.database import Base, engine, get_db
from app import models
from app.schemas import (
    CompanyCreate,
    CompanyOut,
    DealCreate,
    DealOut,
    EventOut,
)
from app.database import Base, engine, get_db


# Создаём таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AUXO — цифровой офис",
    version="0.1.0",
)

# CORS (чтобы фронт спокойно ходил к API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Отдаём ui/
app.mount("/ui", StaticFiles(directory="ui", html=True), name="ui")


@app.get("/")
def root():
    return {"message": "AUXO backend работает"}


# ---------- Компании ----------

@app.post("/companies", response_model=CompanyOut)
def create_company(company_in: CompanyCreate, db: Session = Depends(get_db)):
    company = models.Company(**company_in.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@app.get("/companies", response_model=List[CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    companies = db.query(models.Company).order_by(models.Company.id.desc()).all()
    return companies


# ---------- Сделки ----------

@app.post("/deals", response_model=DealOut)
def create_deal(deal_in: DealCreate, db: Session = Depends(get_db)):
    company = db.query(models.Company).filter(models.Company.id == deal_in.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Компания не найдена")

    deal = models.Deal(
        company_id=deal_in.company_id,
        contact_id=deal_in.contact_id,
        title=deal_in.title,
        description=deal_in.description,
        source=deal_in.source,
        expected_amount=deal_in.expected_amount,
        pipeline=deal_in.pipeline,
        stage="lead_new",
    )
    db.add(deal)

    # Событие: сделка создана вручную
    event = models.Event(
        company_id=deal.company_id,
        deal_id=deal.id,
        event_type="deal_created",
        description="Сделка создана вручную через API",
    )
    db.add(event)

    db.commit()
    db.refresh(deal)
    return deal


@app.get("/deals", response_model=List[DealOut])
def list_deals(db: Session = Depends(get_db)):
    deals = db.query(models.Deal).order_by(models.Deal.id.desc()).all()
    return deals


# ---------- События (для UI "События") ----------

@app.get("/events", response_model=List[EventOut])
def list_events(db: Session = Depends(get_db)):
    events = db.query(models.Event).order_by(models.Event.created_at.desc()).limit(200).all()
    return events


# ---------- Приём лидов из внешних источников ----------

class LeadIntakeIn(CompanyCreate.__class__):  # простой хак, чтобы не плодить кучу схем
    ...
# На самом деле сделаем нормальную схему:

from pydantic import BaseModel
from typing import Optional


class LeadIntakeIn(BaseModel):
    company_name: Optional[str] = None
    contact_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    message: Optional[str] = None
    source: Optional[str] = None
    expected_amount: Optional[float] = None


@app.post("/intake/lead", response_model=DealOut)
def intake_lead(payload: LeadIntakeIn, db: Session = Depends(get_db)):
    """
    Универсальная входная точка для всех лидов:
    - сайт
    - формы
    - чаты
    - маркетплейсы
    - боты
    """
    data = LeadIntakeData(
        company_name=payload.company_name,
        contact_name=payload.contact_name,
        phone=payload.phone,
        email=payload.email,
        message=payload.message,
        source=payload.source,
        expected_amount=payload.expected_amount,
    )
    deal = create_lead(db, data)
    return deal
