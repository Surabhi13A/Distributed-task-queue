from app.core.celery_app import celery_app
import time


@celery_app.task(name="tasks.process_analytics", bind=True, max_retries=3)
async def process_analytics(
    self, dataset_id: str, aggregation_type: str, params: dict, filters: dict
) -> dict:
    try:
        task_steps = 5
        for i in range(task_steps):
            time.sleep(2)
            progress = (i + 1) * 100 // task_steps
            self.update_state(state="PROGRESS", meta={"progress": progress})
        result = {
            "dataset_id": dataset_id,
            "aggregation_type": aggregation_type,
            "status": "completed",
        }
        return result
    except Exception as e:
        self.retry(exc=e, countdown=2**self.request.retries)
