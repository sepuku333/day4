from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

PriorityType = Literal["low", "medium", "high"]
StatusType = Literal["new", "in_progress", "resolved", "closed"]

class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=2000)
    priority: PriorityType = "medium"

class TicketAssign(BaseModel):
    assignee_id: int

class TicketStatusUpdate(BaseModel):
    status: StatusType

class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=1000)

class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    author_id: int
    text: str
    created_at: datetime

class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    priority: PriorityType
    status: StatusType
    author_id: int
    assignee_id: int | None
    created_at: datetime
