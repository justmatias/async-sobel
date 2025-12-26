"""Storage services for entry server."""

from google.cloud import storage  # type: ignore

from entry_server.settings import settings


def get_storage_client() -> storage.Client:
    """Get the Google Cloud Storage client."""
    if settings.GOOGLE_APPLICATION_CREDENTIALS:
        return storage.Client.from_service_account_json(
            settings.GOOGLE_APPLICATION_CREDENTIALS
        )
    return storage.Client()


def check_result(task_id: str) -> str | None:
    """
    Check if the result file exists in the bucket.

    Args:
        task_id: The ID of the task.

    Returns:
        str | None: The public URL if exists, else None.
    """
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    bucket_object = f"results/{task_id}.png"
    blob = bucket.blob(bucket_object)

    if not blob.exists():
        return None

    return blob.public_url
