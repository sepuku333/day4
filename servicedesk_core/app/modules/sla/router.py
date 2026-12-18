from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import get_current_user, require_role
from app.modules.users.schemas import UserRead
from app.modules.sla.schemas import SLARecordRead
from app.modules.sla.service import SLAService

router = APIRouter(prefix="/api/sla", tags=["SLA"])

@router.get("/tickets/{ticket_id}", response_model=SLARecordRead)
async def get_sla(ticket_id: int, user: UserRead = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await SLAService(db).get_sla_by_ticket(ticket_id)

@router.post("/check-overdue", response_model=list[SLARecordRead])
async def check_overdue(user: UserRead = Depends(require_role("agent", "admin")), db: AsyncSession = Depends(get_db)):
    return await SLAService(db).check_overdue_slas()
