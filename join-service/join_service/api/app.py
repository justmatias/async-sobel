"""Main API for join service."""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from join_service.api.v1.endpoints import router as v1_router
from join_service.services.consumer import start_consumer


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # pylint: disable=redefined-outer-name,unused-argument
    """Manage application lifespan."""
    asyncio.create_task(start_consumer())
    yield


app = FastAPI(title="Join Service", lifespan=lifespan)
app.include_router(v1_router, prefix="/api", tags=["v1"])
