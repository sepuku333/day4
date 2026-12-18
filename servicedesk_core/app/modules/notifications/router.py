from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import require_role
from app.modules.users.schemas import UserRead
from app.modules.notifications.schemas import NotificationRead
from app.modules.notifications.service import NotificationService

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])

@router.get("", response_model=list[NotificationRead])
async def list_notifications(user: UserRead = Depends(require_role("agent", "admin")), db: AsyncSession = Depends(get_db)):
    return await NotificationService(db).get_logs()
