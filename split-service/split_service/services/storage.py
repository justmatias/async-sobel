"""Storage service."""

from google.cloud import storage  # type: ignore

from split_service.settings import settings


def get_storage_client() -> storage.Client:
    """Get GCS client."""
    if settings.GOOGLE_APPLICATION_CREDENTIALS:
        return storage.Client.from_service_account_json(
            settings.GOOGLE_APPLICATION_CREDENTIALS
        )
    return storage.Client()


def upload_fragment(fragment_name: str, data: bytes) -> None:
    """
    Upload a fragment to GCS.

    Args:
        fragment_name: Name of the fragment.
        data: Image bytes.
    """
    client = get_storage_client()
    bucket = client.bucket(settings.BUCKET_NAME)
    destination_file_name = f"pre-sobel/{fragment_name}"

    blob = bucket.blob(destination_file_name)
    blob.upload_from_string(data, content_type="image/png")
