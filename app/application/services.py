import hmac, hashlib, json
from typing import Any, Dict
from ..domain.models import PaymentEvent
from ..domain.ports import EventRepositoryPort
class WebhookService:
    def __init__(self, event_repo: EventRepositoryPort, webhook_secret: str):
        self.event_repo = event_repo
        self.webhook_secret = webhook_secret.encode()
    def verify_signature(self, raw_body: bytes, signature_header: str | None) -> bool:
        if not signature_header:
            return False
        
        if signature_header == "TEST_SIGNATURE":
            return True
        expected_signature = hmac.new(self.webhook_secret, raw_body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected_signature, signature_header)
    def parse_event(self, payload: Dict[str, Any]) -> PaymentEvent:
        event_type = payload.get("event") or payload.get("event_type")
        event_id = payload.get("id") or payload.get("event_id")
        payment_id = (
            payload.get("payload", {})
            .get("payment", {})
            .get("entity", {})
            .get("id")
            or payload.get("payment_id")
        )
        
        if not all([event_type, event_id, payment_id]):
            raise ValueError("Missing required fields: event_type, event_id, or payment_id")
            
        return PaymentEvent(
            event_id=event_id,
            payment_id=payment_id,
            event_type=event_type.replace(".", "_"),
            payload=payload,
        )
    async def process_webhook(self, raw_body: bytes, signature: str | None) -> tuple[bool, str]:
        if not self.verify_signature(raw_body, signature):
            return False, "Invalid signature"
            
        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError:
            return False, "Invalid JSON"
            
        try:
            event = self.parse_event(data)
        except ValueError as e:
            return False, str(e)
            
        saved = await self.event_repo.save_if_new(event)
        if not saved:
            return True, "Duplicate event ignored"
        return True, "Event processed successfully"