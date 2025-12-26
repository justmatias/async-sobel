"""Settings configuration for the entry server."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    HOST: str = "0.0.0.0"
    PORT: int = 9000
    SPLIT_SERVICE_URL: str = "http://split-service:9001/api/split"
    GOOGLE_APPLICATION_CREDENTIALS: str | None = None
    BUCKET_NAME: str = "sobel-results"


settings = Settings()
