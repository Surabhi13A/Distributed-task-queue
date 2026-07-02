from fastapi import APIRouter, HTTPException
import uuid
from celery.result import AsyncResult

from app.schemas.task_schemas import (
    AnalyticsRequest,
    ReportRequest,
    TaskStatusResponse,
    TaskSubmittedResponse,
)
from app.tasks.report_tasks import generate_report
from app.tasks.analytics_tasks import process_analytics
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
    elif result.status == "FAILURE":
        return TaskStatusResponse(
            task_id=task_id, status=result.status, error=str(result.result)
        )
    elif result.status in ["PENDING", "STARTED", "RETRY"]:
        return TaskStatusResponse(task_id=task_id, status=result.status)
    elif result.status == "PROGRESS":
        return TaskStatusResponse(
            task_id=task_id, status=result.status, progress=result.info.get("progress")
        )
    else:
        return TaskStatusResponse(task_id=task_id, status=result.status)


@router.post("/analytics", status_code=202)
async def submit_analytics(request: AnalyticsRequest) -> TaskSubmittedResponse:
    task = process_analytics.delay(
        task_id=str(uuid.uuid4()),
        aggregation_type=request.aggregation_type,
        params=request.params,
        filters=request.filters,
    )
    return TaskSubmittedResponse(
        task_id=task.id, status="submitted", message="Task queued successfully"
    )


@router.delete("/{task_id}", status_code=204, response_model=None)
async def delete_task(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    if result.status in ["SUCCESS", "FAILURE", "REVOKED"]:
        raise HTTPException(status_code=409, detail="Task already completed or revoked")
    result.revoke(terminate=True)
    return None
