"""API Router for split service."""

import uuid

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from split_service.services.queue import rabbitmq_client
from split_service.services.splitter import split_image_data
from split_service.services.state import init_task_state
from split_service.services.storage import upload_fragment
from split_service.settings import settings

router = APIRouter()


@router.get("/status")
async def status() -> JSONResponse:
    """Status endpoint."""
    return JSONResponse(
        content={
            "code": "200",
            "status": "OK",
            "description": "Split service is working...",
        }
    )


@router.post("/split/{task_id}")
async def split(task_id: str, image: UploadFile = File(...)) -> JSONResponse:
    """
    Split an image into fragments and distribute tasks.

    Args:
        task_id: The ID of the task.
        image: The image file.

    Returns:
        JSONResponse: Status of the operation.
    """
    num_fragments = settings.FRAGMENTS_COUNT
    if num_fragments < 1 or num_fragments > 20:
        return JSONResponse(
            content={"Bad request": "El número de fragmentos debe estar entre 1 y 20"},
            status_code=400,
        )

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
                    "Bad request": "Formato de imagen no válido. Solo se permiten archivos PNG, JPG o BMP."
                },
                status_code=400,
            )

        try:
            fragments_data = split_image_data(image_data, num_fragments)
        except ValueError:
            return JSONResponse(
                content={
                    "Internal server error": "Ocurrió un error al procesar la imagen (decode failed)"
                },
                status_code=500,
            )

        subtasks = []
        fragment_names = []

        for fragment_name, fragment_bytes in fragments_data:
            upload_fragment(fragment_name, fragment_bytes)

            subtask_id = str(uuid.uuid4())
            await rabbitmq_client.publish(task_id, subtask_id, fragment_name)

            subtasks.append(subtask_id)
            fragment_names.append(fragment_name)

        await init_task_state(task_id, subtasks, fragment_names)

        return JSONResponse(
            content={"OK": "Imagen fragmentada correctamente"}, status_code=200
        )

    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"Error: {e}")
        return JSONResponse(
            content={
                "Internal server error": "Ocurrio un error al dividir la imagen. Reintente en unos momentos."
            },
            status_code=500,
        )
