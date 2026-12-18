import logging
from sqlalchemy.ext.asyncio import AsyncSession
import app.core.database as core_db
from app.core.events import event_bus, TicketStatusChangedEvent, SLABreachedEvent
from app.modules.notifications.repository import NotificationRepository
from app.modules.notifications.schemas import NotificationRead

logger = logging.getLogger("servicedesk.notifications")

class NotificationService:
    def __init__(self, db: AsyncSession):
        self.repo = NotificationRepository(db)
    async def send_notification(self, recipient_id: int, message: str, channel: str = "console"):
        logger.info("[NOTIFICATION][%s] To #%s: %s", channel.upper(), recipient_id, message)
        return NotificationRead.model_validate(await self.repo.create(recipient_id, message, channel))
    async def get_logs(self):
        return [NotificationRead.model_validate(i) for i in await self.repo.list_all()]

async def on_status_changed(event: TicketStatusChangedEvent):
    async with core_db.AsyncSessionLocal() as db:
        await NotificationService(db).send_notification(event.author_id, f"Ticket #{event.ticket_id}: {event.old_status} to {event.new_status}", "console")

async def on_sla_breached(event: SLABreachedEvent):
    async with core_db.AsyncSessionLocal() as db:
        await NotificationService(db).send_notification(0, f"SLA breached for ticket #{event.ticket_id}", "console")

def register_notification_handlers():
    event_bus.subscribe(TicketStatusChangedEvent, on_status_changed)
    event_bus.subscribe(SLABreachedEvent, on_sla_breached)
