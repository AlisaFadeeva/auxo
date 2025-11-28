from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EventOut(BaseModel):
    id: int
    company_id: Optional[int] = None
    deal_id: Optional[int] = None

    event_type: str
    description: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
