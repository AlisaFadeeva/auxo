from typing import Optional
from pydantic import BaseModel, ConfigDict


class DealCreate(BaseModel):
    """Что принимаем при создании сделки через API/UI"""

    company_id: int
    contact_id: Optional[int] = None

    title: str = "Сделка"
    description: Optional[str] = None

    source: Optional[str] = None
    expected_amount: Optional[float] = None
    pipeline: Optional[str] = None


class DealOut(BaseModel):
    """Что отдаём на фронт"""

    id: int
    company_id: int
    contact_id: Optional[int] = None

    title: str
    description: Optional[str] = None

    stage: str
    pipeline: Optional[str] = None

    lead_heat: Optional[str] = None
    lead_score: Optional[int] = None

    expected_amount: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)
