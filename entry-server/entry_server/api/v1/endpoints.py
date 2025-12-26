"""API Router for entry server."""

import os
import uuid

import httpx
from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from entry_server.services.storage import check_result
from entry_server.settings import settings

router = APIRouter()


@router.get("/status")
async def status_endpoint() -> JSONResponse:
    """Check the status of the service."""
    return JSONResponse(
        content={
            "code": "200",
            "status": "OK",
            "description": "Entry server is working!",
        }
    )


@router.get("/result/{task_id}")
async def get_result_endpoint(task_id: str) -> JSONResponse:
    """
    Retrieve the result of a task.

    Args:
        task_id: The ID of the task to check.

    Returns:
        JSONResponse: status of the task or the result URL.
    """
    url = check_result(task_id)
    if url:
        return JSONResponse(
            content={
                "COMPLETED": f"Sobel result for image {task_id} is available",
                "URL": url,
            },
            status_code=200,
        )
    return JSONResponse(
        content={
            "PENDING": f"Sobel result for image {task_id} is not yet available. Please try again later."
        },
        status_code=200,
    )


@router.post("/result/{task_id}")
async def store_result(task_id: str, image: UploadFile = File(...)) -> JSONResponse:
    """
    Store the final result of the Sobel process (legacy local storage).

    Args:
        task_id: The ID of the task.
        image: The image file to store.

    Returns:
        JSONResponse: confirmation message.
    """
    image_data = await image.read()
    file_name = f"{task_id}.png"

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", file_name), "wb") as f:
        f.write(image_data)

    return JSONResponse(
        content={"OK": f"Sobel result for image {task_id} stored successfully"},
        status_code=200,
    )


@router.post("/sobel")
async def start_sobel(image: UploadFile = File(...)) -> JSONResponse:
    """
    Initiate the Sobel processing pipeline.

    Args:
        image: The image to process.

    Returns:
        JSONResponse: Task ID or error message.
    """
    try:
        image_data = await image.read()

        is_valid = False
        if image_data.startswith(b"\x89PNG\r\n\x1a\n"):
            is_valid = True
        elif image_data.startswith(b"\xff\xd8\xff"):
            is_valid = True
        elif image_data.startswith(b"BM"):
            is_valid = True

        if not is_valid:
            return JSONResponse(
                content={
                    "Bad request": "Invalid image format. Only PNG, JPG, or BMP are allowed."
                },
                status_code=400,
            )

        task_id = str(uuid.uuid4())

        # Async call to split service
        split_url = f"{settings.SPLIT_SERVICE_URL}/{task_id}"

        async with httpx.AsyncClient() as client:
            files = {
                "image": (image.filename or "image.png", image_data, image.content_type)
            }
            response = await client.post(split_url, files=files)

            if response.status_code == 200:
                return JSONResponse(
                    content={"OK": "Sobel process started", "TASK_ID": task_id},
                    status_code=200,
                )
            return JSONResponse(
                content={
                    "Internal server error": "An error occurred while processing the image. Please try again later."
                },
                status_code=500,
            )

    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"Error: {e}")
        return JSONResponse(
            content={
                "Internal server error": "An error occurred while processing the image. Please try again later."
            },
            status_code=500,
        )
