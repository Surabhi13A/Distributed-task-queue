from app.core.celery_app import celery_app
import time


@celery_app.task(
    name="tasks.generate_report", bind=True, max_retries=3, default_retry_delay=5
)
def generate_report(self, report_id: str, report_type: str, params: dict) -> dict:
    try:
        task_steps = 5
        for step in task_steps:
            progress = (step + 1) * 100 // task_steps
            self.update_state(state="PROGRESS", meta={"progress": progress})
        time.sleep(5)
        result = {
            "report_id": report_id,
            "report_type": report_type,
            "status": "completed",
        }
        return result
    except Exception as e:
        self.retry(exc=e, countdown=2**self.request.retries)
