FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

RUN useradd -m -d /home/nonroot -s /bin/bash nonroot

WORKDIR /app

RUN apt-get update && apt-get install -y libglib2.0-0 libgl1-mesa-glx && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY sobel_service ./sobel_service

RUN chown -R nonroot:nonroot /app

USER nonroot

# Run the application
CMD ["uv", "run", "uvicorn", "sobel_service.api.app:app", "--host", "0.0.0.0", "--port", "80"]
