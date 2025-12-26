FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Create a non-root user
RUN useradd -m -d /home/nonroot -s /bin/bash nonroot

WORKDIR /app

# Install system dependencies for OpenCV if needed (headless usually doesn't need much but libglib often)
RUN apt-get update && apt-get install -y libglib2.0-0 libgl1-mesa-glx && rm -rf /var/lib/apt/lists/*
# Note: opencv-python-headless usually avoids X11 libs but glib is often needed.

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Copy application code
COPY split_service ./split_service

# Change ownership
RUN chown -R nonroot:nonroot /app

USER nonroot

EXPOSE 8080

# Run the application
CMD ["uv", "run", "uvicorn", "split_service.api.app:app", "--host", "0.0.0.0", "--port", "8080"]
