FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Create a non-root user
RUN useradd -m -d /home/nonroot -s /bin/bash nonroot

WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Copy application code
COPY entry_server ./entry_server

# Change ownership
RUN chown -R nonroot:nonroot /app

USER nonroot

EXPOSE 5000

# Run the application
CMD ["uv", "run", "uvicorn", "entry_server.api.app:app", "--host", "0.0.0.0", "--port", "5000"]
