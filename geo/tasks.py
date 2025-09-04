from celery import shared_task
from .queue import publish_event

@shared_task
def publish_event_async(event: dict):
    return publish_event(event)
