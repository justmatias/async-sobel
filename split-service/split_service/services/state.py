"""Redis state management."""

import json
import time

import redis.asyncio as redis

from split_service.settings import settings

redis_client = redis.from_url(
    f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}", decode_responses=True
)


async def init_task_state(
    task_id: str, subtasks: list[str], fragments: list[str]
) -> None:
    """
    Initialize the state of a task in Redis.

    Args:
        task_id: The task ID.
        subtasks: List of subtask IDs.
        fragments: List of fragment names.
    """
    mapping = {
        "subtasks_count": len(subtasks),
        "completed_subtasks": 0,
        "status": "PENDING",
        "fragments": json.dumps(fragments),
        "created_at": int(time.time()),
        "completed_at": 0,
    }
    await redis_client.hset(task_id, mapping=mapping)  # type: ignore
