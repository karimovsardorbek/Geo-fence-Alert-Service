import json
import os
from redis import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
STREAM = os.getenv("REDIS_STREAM_NAME", "geo-events")

_redis = Redis.from_url(REDIS_URL, decode_responses=True)


def publish_event(event: dict) -> str:
    payload = {k: json.dumps(v) if not isinstance(v, str) else v for k, v in event.items()}
    return _redis.xadd(STREAM, payload)
