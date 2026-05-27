import time
from app.core.celery_app import celery_app


@celery_app.task(name="tasks.generate_report")
def generate_report(report_id: str, report_type: str, params: dict) -> dict:
    time.sleep(5)
    result = {
        "report_id": report_id,
        "report_type": report_type,
        "status": "completed",
    }
    return result
