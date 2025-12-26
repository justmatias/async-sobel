"""FastAPI application for the entry server."""

from fastapi import FastAPI

from entry_server.api.v1.endpoints import router as v1_router

app = FastAPI(title="Entry Server")

app.include_router(v1_router, prefix="/api", tags=["v1"])
