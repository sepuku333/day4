from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import app.core.database as core_db
from app.core.events import event_bus, TicketCreatedEvent, SLABreachedEvent
from app.modules.sla.repository import SLARepository
from app.modules.sla.schemas import SLARecordRead

PRIORITY_HOURS = {"high": 2, "medium": 8, "low": 24}

class SLAService:
    def __init__(self, db: AsyncSession):
        self.repo = SLARepository(db)
    @staticmethod
    def calculate_deadline(created_at: datetime, priority: str) -> datetime:
        base = created_at if created_at.tzinfo else created_at.replace(tzinfo=timezone.utc)
        return base + timedelta(hours=PRIORITY_HOURS.get(priority, 8))
    async def create_sla_for_ticket(self, ticket_id: int, priority: str, created_at: datetime) -> SLARecordRead:
        return SLARecordRead.model_validate(await self.repo.create(ticket_id, self.calculate_deadline(created_at, priority)))
    async def get_sla_by_ticket(self, ticket_id: int) -> SLARecordRead:
        r = await self.repo.get_by_ticket_id(ticket_id)
        if not r: raise HTTPException(status_code=404, detail="SLA not found")
        return SLARecordRead.model_validate(r)
    async def check_overdue_slas(self, now: datetime | None = None) -> list[SLARecordRead]:
        overdue = await self.repo.get_active_overdue(now or datetime.now(timezone.utc))
        out = list()
        for r in overdue:
            r.is_breached = True
            saved = await self.repo.save(r)
            await event_bus.publish(SLABreachedEvent(ticket_id=saved.ticket_id, deadline_at=saved.deadline_at))
            out.append(SLARecordRead.model_validate(saved))
        return out

async def on_ticket_created(event: TicketCreatedEvent) -> None:
    async with core_db.AsyncSessionLocal() as db:
        await SLAService(db).create_sla_for_ticket(event.ticket_id, event.priority, event.created_at)

def register_sla_handlers() -> None:
    event_bus.subscribe(TicketCreatedEvent, on_ticket_created)
