from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import get_current_user, require_role
from app.modules.users.schemas import UserRead
from app.modules.tickets.schemas import TicketCreate, TicketRead, TicketAssign, TicketStatusUpdate, CommentCreate, CommentRead, PriorityType, StatusType
from app.modules.tickets.service import TicketService

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

@router.post("", response_model=TicketRead, status_code=201)
async def create_ticket(data: TicketCreate, user: UserRead = Depends(require_role("client", "admin")), db: AsyncSession = Depends(get_db)):
    return await TicketService(db).create_ticket(data, user.id)

@router.get("", response_model=list[TicketRead])
async def list_tickets(status: StatusType | None = None, priority: PriorityType | None = None, skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), user: UserRead = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await TicketService(db).get_tickets(status, priority, skip, limit)

@router.patch("/{ticket_id}/assign", response_model=TicketRead)
async def assign_ticket(ticket_id: int, data: TicketAssign, user: UserRead = Depends(require_role("agent", "admin")), db: AsyncSession = Depends(get_db)):
    return await TicketService(db).assign_agent(ticket_id, data.assignee_id)

@router.patch("/{ticket_id}/status", response_model=TicketRead)
async def update_status(ticket_id: int, data: TicketStatusUpdate, user: UserRead = Depends(require_role("agent", "admin")), db: AsyncSession = Depends(get_db)):
    return await TicketService(db).change_status(ticket_id, data.status)

@router.post("/{ticket_id}/comments", response_model=CommentRead, status_code=201)
async def add_comment(ticket_id: int, data: CommentCreate, user: UserRead = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await TicketService(db).add_comment(ticket_id, user.id, data)
