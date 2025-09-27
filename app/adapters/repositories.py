from typing import List
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from .db import PaymentEventORM
from ..domain.models import PaymentEvent
from ..domain.ports import EventRepositoryPort

class SqlAlchemyEventRepository(EventRepositoryPort):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
    async def save_if_new(self, event: PaymentEvent) -> bool:
        orm = PaymentEventORM(
            event_id=event.event_id,
            payment_id=event.payment_id,
            event_type=event.event_type,
            payload=event.payload,
            received_at=event.received_at,
        )
        self.db_session.add(orm)
        try:
            await self.db_session.commit()
            return True
        except IntegrityError:
            await self.db_session.rollback()
            return False
    async def list_by_payment(self, payment_id: str) -> List[PaymentEvent]:
        stmt = (
            select(PaymentEventORM)
            .where(PaymentEventORM.payment_id == payment_id)
            .order_by(PaymentEventORM.received_at.asc())
        )
        result_rows = (await self.db_session.execute(stmt)).scalars().all()
        return [
            PaymentEvent(
                event_id=row.event_id,
                payment_id=row.payment_id,
                event_type=row.event_type,
                payload=row.payload,
                received_at=row.received_at,
            )
            for row in result_rows
        ]
