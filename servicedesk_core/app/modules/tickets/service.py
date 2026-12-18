from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.events import event_bus, TicketCreatedEvent, TicketStatusChangedEvent
from app.modules.users.service import get_user_by_id
from app.modules.tickets.repository import TicketRepository
from app.modules.tickets.schemas import TicketCreate, TicketRead, CommentCreate, CommentRead

VALID_TRANSITIONS = {"new": {"in_progress", "closed"}, "in_progress": {"resolved", "closed"}, "resolved": {"closed", "in_progress"}, "closed": set()}

class TicketService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = TicketRepository(db)
    async def create_ticket(self, data: TicketCreate, author_id: int) -> TicketRead:
        t = await self.repo.create(data.title, data.description, data.priority, author_id)
        await event_bus.publish(TicketCreatedEvent(ticket_id=t.id, priority=t.priority, author_id=t.author_id, created_at=t.created_at))
        return TicketRead.model_validate(t)
    async def get_tickets(self, status: str | None = None, priority: str | None = None, skip: int = 0, limit: int = 20) -> list[TicketRead]:
        return [TicketRead.model_validate(t) for t in await self.repo.list_tickets(status, priority, skip, limit)]
    async def assign_agent(self, ticket_id: int, assignee_id: int) -> TicketRead:
        t = await self.repo.get_by_id(ticket_id)
        if not t: raise HTTPException(status_code=404, detail="Ticket not found")
        agent = await get_user_by_id(self.db, assignee_id)
        if not agent or agent.role not in ("agent", "admin"): raise HTTPException(status_code=400, detail="Invalid agent")
        t.assignee_id = assignee_id
        return TicketRead.model_validate(await self.repo.save(t))
    async def change_status(self, ticket_id: int, new_status: str) -> TicketRead:
        t = await self.repo.get_by_id(ticket_id)
        if not t: raise HTTPException(status_code=404, detail="Ticket not found")
        if new_status not in VALID_TRANSITIONS.get(t.status, set()): raise HTTPException(status_code=400, detail="Invalid transition")
        old = t.status
        t.status = new_status
        u = await self.repo.save(t)
        await event_bus.publish(TicketStatusChangedEvent(ticket_id=u.id, old_status=old, new_status=new_status, author_id=u.author_id, assignee_id=u.assignee_id))
        return TicketRead.model_validate(u)
    async def add_comment(self, ticket_id: int, author_id: int, data: CommentCreate) -> CommentRead:
        if not await self.repo.get_by_id(ticket_id): raise HTTPException(status_code=404, detail="Ticket not found")
        return CommentRead.model_validate(await self.repo.add_comment(ticket_id, author_id, data.text))
