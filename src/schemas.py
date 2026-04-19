# src/schemas.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from src.models import StatusEnum, PriorityEnum

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: StatusEnum = StatusEnum.pending
    priority: PriorityEnum = PriorityEnum.medium
    tags: Optional[List[str]] = []

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[StatusEnum] = None
    priority: Optional[PriorityEnum] = None
    tags: Optional[List[str]] = None

class Task(TaskBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# AI功能相关的Schema
class NLPTaskRequest(BaseModel):
    text: str = Field(..., description="自然语言描述的任务")

class TagSuggestionRequest(BaseModel):
    title: str
    description: Optional[str] = None

# 任务总结请求模型
class TaskSummaryRequest(BaseModel):
    tasks: List[dict]  

# 任务拆解请求模型
class TaskBreakdownRequest(BaseModel):
    title: str
    description: Optional[str] = None