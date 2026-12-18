from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Awaitable, Any, Dict, List, Type

@dataclass
class DomainEvent:
    pass

@dataclass
class TicketCreatedEvent(DomainEvent):
    ticket_id: int
    priority: str
    author_id: int
    created_at: datetime

@dataclass
class TicketStatusChangedEvent(DomainEvent):
    ticket_id: int
    old_status: str
    new_status: str
    author_id: int
    assignee_id: int | None

@dataclass
class SLABreachedEvent(DomainEvent):
    ticket_id: int
    deadline_at: datetime

EventHandler = Callable[[Any], Awaitable[None]]

class EventBus:
    def __init__(self) -> None:
        self._subscribers: Dict[Type[DomainEvent], List[EventHandler]] = {}
    def subscribe(self, event_type: Type[DomainEvent], handler: EventHandler) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)
    async def publish(self, event: DomainEvent) -> None:
        for handler in self._subscribers.get(type(event), []):
            await handler(event)

event_bus = EventBus()
