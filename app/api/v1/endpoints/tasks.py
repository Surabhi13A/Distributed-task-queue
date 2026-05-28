from fastapi import APIRouter
import uuid
from celery.result import AsyncResult

from app.schemas.task_schemas import (
    ReportRequest,
    TaskStatusResponse,
    TaskSubmittedResponse,
)
from app.tasks.report_tasks import generate_report
from app.core.celery_app import celery_app

router = APIRouter()


@router.post("/tasks", response_model=TaskSubmittedResponse, status_code=202)
async def submit_task(request: ReportRequest):
    task = generate_report.delay(
        task_id=str(uuid.uuid4()),
        report_type=request.report_type,
        params=request.params,
    )
    return TaskSubmittedResponse(
        task_id=task.id, status="submitted", message="Task queued successfully"
    )


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    if result.status == "SUCCESS":
        return TaskStatusResponse(
            task_id=task_id, status=result.status, result=result.result
        )
    else:
        return TaskStatusResponse(task_id=task_id, status=result.status)
