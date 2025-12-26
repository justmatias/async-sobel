"""RabbitMQ consumer for sobel service."""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import aio_pika
from loguru import logger

from sobel_service.services.processor import apply_sobel
from sobel_service.services.storage import download_fragment, upload_processed_fragment
from sobel_service.settings import settings

executor = ThreadPoolExecutor(max_workers=4)


async def process_subtask(
    message: aio_pika.abc.AbstractIncomingMessage,
    exchange: aio_pika.abc.AbstractExchange,
) -> None:
    """
    Process a single subtask message.

    Args:
        message: The RabbitMQ message.
        exchange: The exchange to publish results to.
    """
    async with message.process():
        try:
            body = json.loads(message.body)
            fragment_name = body["fragment_name"]
            task_id = body["task_id"]
            subtask_id = body["subtask_id"]

            logger.info(f"Processing fragment {fragment_name} for task {task_id}")

            loop = asyncio.get_event_loop()

            image_data = await loop.run_in_executor(
                executor, download_fragment, fragment_name
            )

            processed_data = await loop.run_in_executor(
                executor, apply_sobel, image_data
            )

            await loop.run_in_executor(
                executor, upload_processed_fragment, fragment_name, processed_data
            )

            new_subtask = {
                "task_id": task_id,
                "subtask_id": subtask_id,
                "fragment_name": fragment_name,
            }

            msg = aio_pika.Message(
                body=json.dumps(new_subtask).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )

            await exchange.publish(msg, routing_key="post")
            logger.info(f"Finished fragment {fragment_name}")

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error(f"Error processing message: {e}")
            raise e


async def start_consumer() -> None:
    """Start the RabbitMQ consumer loop."""
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)

    exchange = await channel.declare_exchange(
        "sobel", aio_pika.ExchangeType.DIRECT, durable=True
    )

    queue = await channel.declare_queue("pre-sobel", durable=True)
    await queue.bind(exchange, routing_key="pre")

    logger.info(" [*] Waiting for messages...")

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            await process_subtask(message, exchange)
