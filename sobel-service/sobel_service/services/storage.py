"""Storage service for sobel worker."""

from google.cloud import storage  # type: ignore

from sobel_service.settings import settings


def get_storage_client() -> storage.Client:
    """Get GCS client."""
    if settings.GOOGLE_APPLICATION_CREDENTIALS:
        return storage.Client.from_service_account_json(
            settings.GOOGLE_APPLICATION_CREDENTIALS
        )
    return storage.Client()


def download_fragment(fragment_name: str) -> bytes:
    """Download fragment bytes from GCS."""
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    source_blob_name = f"pre-sobel/{fragment_name}"
    blob = bucket.blob(source_blob_name)

    return blob.download_as_bytes()  # type: ignore


def upload_processed_fragment(fragment_name: str, data: bytes) -> None:
    """Upload processed fragment to GCS."""
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    destination_file_name = f"post-sobel/{fragment_name}"

    blob = bucket.blob(destination_file_name)
    blob.upload_from_string(data, content_type="image/png")
