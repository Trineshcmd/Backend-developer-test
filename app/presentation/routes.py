from fastapi import APIRouter, Request, Header, HTTPException, status, Depends
from typing import Optional
from ..application.services import WebhookService
from ..adapters.repositories import SqlAlchemyEventRepository
from ..adapters.db import async_session
from ..config import settings

router = APIRouter()

async def get_webhook_service():
    async with async_session() as db_session:
        event_repo = SqlAlchemyEventRepository(db_session)
        yield WebhookService(event_repo, settings.WEBHOOK_SHARED_SECRET)

@router.post("/webhook/payments")
async def receive_webhook(
    request: Request,
    x_razorpay_signature: Optional[str] = Header(None),
    webhook_service: WebhookService = Depends(get_webhook_service),
):
    raw_body = await request.body()
    success, message = await webhook_service.process_webhook(raw_body, x_razorpay_signature)
    
    if not success:
        if message == "Invalid JSON":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        if message == "Invalid signature":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"status": "ok", "message": message}

@router.get("/payments/{payment_id}/events")
async def list_events(payment_id: str, webhook_service: WebhookService = Depends(get_webhook_service)):
    async with async_session() as db_session:
        event_repo = SqlAlchemyEventRepository(db_session)
        events = await event_repo.list_by_payment(payment_id)
    
    return [
        {
            "event_type": event.event_type,
            "received_at": event.received_at.isoformat() + "Z"
        }
        for event in events
    ]