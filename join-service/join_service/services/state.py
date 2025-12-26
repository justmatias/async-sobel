"""Redis state management."""

import time

import redis.asyncio as redis

from join_service.settings import settings

redis_client = redis.from_url(
    f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}", decode_responses=True
)


async def increment_completed_subtasks(task_id: str) -> tuple[int, int, str]:
    """
    Increments completed_subtasks and returns (new_completed_count, total_count, fragments_json).

    Args:
        task_id: Task ID.

    Returns:
        tuple[int, int, str]: completed_count, total_count, fragments_json.
    """
    completed = await redis_client.hincrby(task_id, "completed_subtasks", 1)  # type: ignore

    task_data = await redis_client.hmget(task_id, ["subtasks_count", "fragments"])  # type: ignore
    total = int(task_data[0]) if task_data[0] else 0
    fragments = task_data[1] if task_data[1] else "[]"

    return completed, total, fragments


async def mark_task_completed(task_id: str) -> None:
    """Mark task as completed in Redis."""
    await redis_client.hmset(
        task_id,
        {  # type: ignore
            "status": "COMPLETED",
            "completed_at": int(time.time()),
        },
    )
