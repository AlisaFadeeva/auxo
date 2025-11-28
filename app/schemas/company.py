from typing import Optional
from pydantic import BaseModel, ConfigDict


class CompanyBase(BaseModel):
    name: str
    inn: Optional[str] = None
    industry: Optional[str] = None
    city: Optional[str] = None
    annual_revenue: Optional[float] = None
    is_vip: bool = False


class CompanyCreate(CompanyBase):
    """Для создания компании через API"""
    pass


class CompanyOut(CompanyBase):
    """То, что отдаём на фронт"""
    id: int

    model_config = ConfigDict(from_attributes=True)
