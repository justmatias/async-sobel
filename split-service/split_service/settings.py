"""Settings for the split service."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    FRAGMENTS_COUNT: int = 16
    BUCKET_NAME: str = "sobel-results"
    GOOGLE_APPLICATION_CREDENTIALS: str | None = None
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    RABBITMQ_HOST: str = "rabbitmq"
    RABBITMQ_USER: str = "guest"
    RABBITMQ_PASS: str = "guest"

    @property
    def rabbitmq_url(self) -> str:
        """Get the RabbitMQ URL."""
        return f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASS}@{self.RABBITMQ_HOST}/"


settings = Settings()
