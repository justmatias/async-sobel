"""Settings for sobel service."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    BUCKET_NAME: str = "sobel-results"
    GOOGLE_APPLICATION_CREDENTIALS: str | None = None
    RABBITMQ_HOST: str = "rabbitmq"
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASS: str = "guest"

    @property
    def rabbitmq_url(self) -> str:
        """Get RabbitMQ URL."""
        return f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASS}@{self.RABBITMQ_HOST}/"


settings = Settings()
