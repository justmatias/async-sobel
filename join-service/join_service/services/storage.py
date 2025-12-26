"""Storage service for join worker."""

from google.cloud import storage  # type: ignore

from join_service.settings import settings


def get_storage_client() -> storage.Client:
    """Get GCS client."""
    if settings.GOOGLE_APPLICATION_CREDENTIALS:
        return storage.Client.from_service_account_json(
            settings.GOOGLE_APPLICATION_CREDENTIALS
        )
    return storage.Client()


def download_fragment(fragment_name: str) -> bytes:
    """Download fragment and delete from GCS."""
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    blob = bucket.blob(f"post-sobel/{fragment_name}")
    data = blob.download_as_bytes()  # type: ignore

    try:
        blob.delete()
    except Exception as e:  # pylint: disable=broad-exception-caught
        print(f"Warning: Failed to delete fragment {fragment_name}: {e}")

    return data  # type: ignore


def upload_result(task_id: str, data: bytes) -> None:
    """Upload final result to GCS."""
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    blob = bucket.blob(f"results/{task_id}.png")
    blob.upload_from_string(data, content_type="image/png")
