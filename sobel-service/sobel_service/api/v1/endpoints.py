"""API Router for sobel service."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get("/status")
async def status() -> JSONResponse:
    """Status endpoint."""
    return JSONResponse(
        content={
            "code": "200",
            "status": "OK",
            "description": "Sobel service is running",
        }
    )
