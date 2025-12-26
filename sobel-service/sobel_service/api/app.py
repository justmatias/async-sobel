"""Main app for sobel service."""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from sobel_service.api.v1.endpoints import router as v1_router
from sobel_service.services.consumer import start_consumer


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # pylint: disable=redefined-outer-name,unused-argument
    """Manage application lifespan."""
    # Start consumer in background
    asyncio.create_task(start_consumer())
    yield


app = FastAPI(title="Sobel Service", lifespan=lifespan)
app.include_router(v1_router, prefix="/api", tags=["v1"])
