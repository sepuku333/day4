from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.tickets.models import Ticket, TicketComment

class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    async def create(self, title: str, description: str, priority: str, author_id: int):
        t = Ticket(title=title, description=description, priority=priority, author_id=author_id)
        self.db.add(t)
        await self.db.commit()
        await self.db.refresh(t)
        return t
    async def get_by_id(self, ticket_id: int):
        return await self.db.get(Ticket, ticket_id)
    async def list_tickets(self, status: str | None = None, priority: str | None = None, offset: int = 0, limit: int = 20):
        stmt = select(Ticket).order_by(Ticket.id.desc())
        if status: stmt = stmt.where(Ticket.status == status)
        if priority: stmt = stmt.where(Ticket.priority == priority)
        res = await self.db.execute(stmt.offset(offset).limit(limit))
        return list(res.scalars().all())
    async def save(self, ticket: Ticket):
        await self.db.commit()
        await self.db.refresh(ticket)
        return ticket
    async def add_comment(self, ticket_id: int, author_id: int, text: str):
        c = TicketComment(ticket_id=ticket_id, author_id=author_id, text=text)
        self.db.add(c)
        await self.db.commit()
        await self.db.refresh(c)
        return c
