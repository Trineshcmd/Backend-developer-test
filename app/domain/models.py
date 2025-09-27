from datetime import datetime
from pydantic import BaseModel, Field
from typing import Any, Dict
class PaymentEvent(BaseModel):
    event_id: str
    payment_id: str
    event_type: str
    payload: Dict[str, Any]
    received_at: datetime = Field(default_factory=datetime.utcnow)