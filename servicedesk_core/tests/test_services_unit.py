from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
import pytest
from app.modules.sla.service import SLAService
from app.modules.tickets.service import TicketService
from app.modules.tickets.schemas import TicketCreate
from app.modules.notifications.service import NotificationService

def test_sla_deadline():
    base = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
    assert SLAService.calculate_deadline(base, "high") == datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)
    assert SLAService.calculate_deadline(base, "medium") == datetime(2026, 12, 18, 18, 0, tzinfo=timezone.utc)
    assert SLAService.calculate_deadline(base, "low") == datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)

@pytest.mark.asyncio
async def test_ticket_service_mocked():
    import app.modules.tickets.service as ts
    ts.event_bus.publish = AsyncMock()
    svc = TicketService(AsyncMock())
    fake = MagicMock(id=1, title="VPN", description="Err", priority="high", status="new", author_id=10, assignee_id=None, created_at=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc))
    svc.repo.create = AsyncMock(return_value=fake)
    res = await svc.create_ticket(TicketCreate(title="VPN", description="Err", priority="high"), author_id=10)
    assert res.id == 1

@pytest.mark.asyncio
async def test_notification_mocked():
    svc = NotificationService(AsyncMock())
    svc.repo.create = AsyncMock(return_value=MagicMock(id=1, recipient_id=5, message="Hi", channel="console", sent_at=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)))
    res = await svc.send_notification(5, "Hi")
    assert res.recipient_id == 5
