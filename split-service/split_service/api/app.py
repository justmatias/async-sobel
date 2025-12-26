"""Main API for split service."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from split_service.api.v1.endpoints import router as v1_router
from split_service.services.queue import rabbitmq_client


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # pylint: disable=redefined-outer-name,unused-argument
    """Manage application lifespan."""
    await rabbitmq_client.connect()
    yield
    await rabbitmq_client.close()


app = FastAPI(title="Split Service", lifespan=lifespan)
app.include_router(v1_router, prefix="/api", tags=["v1"])
