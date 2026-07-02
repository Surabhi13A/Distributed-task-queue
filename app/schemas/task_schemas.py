from __future__ import annotations
from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    report_type: str
    params: dict = Field(default_factory=dict)


class TaskSubmittedResponse(BaseModel):
    task_id: str
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None
    progress: str | None = None


class AnalyticsRequest(BaseModel):
    aggregation_type: str
    params: dict = Field(default_factory=dict)
    filters: dict = Field(default_factory=dict)
