"""RabbitMQ consumer for join service."""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import aio_pika
from loguru import logger

from join_service.services.processor import join_images
from join_service.services.state import (
    increment_completed_subtasks,
    mark_task_completed,
)
from join_service.services.storage import download_fragment, upload_result
from join_service.settings import settings

executor = ThreadPoolExecutor(max_workers=4)


async def process_msg(message: aio_pika.abc.AbstractIncomingMessage) -> None:
    """
    Process completion message.

    Args:
        message: The RabbitMQ message.
    """
    async with message.process():
        try:
            body = json.loads(message.body)
            task_id = body["task_id"]

            logger.info(f"Received completion for fragment in task {task_id}")

            completed, total, fragments_json = await increment_completed_subtasks(
                task_id
            )

            logger.info(f"Task {task_id}: {completed}/{total} subtasks completed")

            if completed == total and total > 0:
                logger.info(f"Task {task_id} completed! Assembling...")

                fragments_list = json.loads(fragments_json)
                loop = asyncio.get_event_loop()

                tasks = []
                for frag in fragments_list:
                    tasks.append(
                        loop.run_in_executor(executor, download_fragment, frag)
                    )

                fragments_data = await asyncio.gather(*tasks)

                result_image = await loop.run_in_executor(
                    executor, join_images, fragments_data
                )

                await loop.run_in_executor(
                    executor, upload_result, task_id, result_image
                )

                await mark_task_completed(task_id)
                logger.info(f"Task {task_id} finished processing.")

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error(f"Error processing join message: {e}")
            raise e


async def start_consumer() -> None:
    """Start the RabbitMQ consumer loop."""
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)

    exchange = await channel.declare_exchange(
        "sobel", aio_pika.ExchangeType.DIRECT, durable=True
    )
    queue = await channel.declare_queue("post-sobel", durable=True)
    await queue.bind(exchange, routing_key="post")

    logger.info(" [*] Join service waiting for messages...")

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            await process_msg(message)
