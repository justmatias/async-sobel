"""RabbitMQ client service."""

import json

import aio_pika

from split_service.settings import settings


class RabbitMQClient:
    """Async RabbitMQ client."""

    def __init__(self) -> None:
        self.connection: aio_pika.abc.AbstractConnection | None = None
        self.channel: aio_pika.abc.AbstractChannel | None = None
        self.exchange: aio_pika.abc.AbstractExchange | None = None

    async def connect(self) -> None:
        """Connect to RabbitMQ and declare exchange."""
        self.connection = await aio_pika.connect_robust(settings.rabbitmq_url)
        self.channel = await self.connection.channel()
        self.exchange = await self.channel.declare_exchange(
            "sobel", aio_pika.ExchangeType.DIRECT, durable=True
        )

    async def publish(self, task_id: str, subtask_id: str, fragment_name: str) -> None:
        """
        Publish a subtask to the queue.

        Args:
            task_id: Main task ID.
            subtask_id: Subtask ID.
            fragment_name: Name of the fragment file.
        """
        if not self.exchange:
            raise RuntimeError("RabbitMQ not connected")

        subtask = {
            "task_id": task_id,
            "subtask_id": subtask_id,
            "fragment_name": fragment_name,
        }

        message = aio_pika.Message(
            body=json.dumps(subtask).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        await self.exchange.publish(message, routing_key="pre")

    async def close(self) -> None:
        """Close the connection."""
        if self.connection:
            await self.connection.close()


rabbitmq_client = RabbitMQClient()
