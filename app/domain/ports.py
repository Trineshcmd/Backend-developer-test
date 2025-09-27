from typing import List, Protocol, Optional
from .models import PaymentEvent
class EventRepositoryPort(Protocol):
    async def save_if_new(self, event: PaymentEvent) -> bool:
        ...
    async def list_by_payment(self, payment_id: str) -> List[PaymentEvent]:
        ...