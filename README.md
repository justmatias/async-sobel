# Async Sobel Filter Service

A distributed system for applying Sobel filters to images using an asynchronous microservices architecture.

## Architecture

The system consists of 4 main services:

1.  **Entry Server (`entry-server`)**:
    -   Entry point for users.
    -   Receives images, stores them (legacy local storage), and initiates processing.
    -   Queries status and retrieves results.
    -   URL: `http://localhost:9000`

2.  **Split Service (`split-service`)**:
    -   Splits images into horizontal strips.
    -   Uploads fragments to Google Cloud Storage.
    -   Publishes subtasks to RabbitMQ.
    -   URL: `http://localhost:9001`

3.  **Sobel Service (`sobel-service`)**:
    -   Worker service (multiple replicas).
    -   Consumes subtasks from RabbitMQ (`pre-sobel`).
    -   Downloads fragments, applies Sobel filter, and uploads results.
    -   Publishes completion events to RabbitMQ (`post-sobel`).
    -   URL: `http://localhost:9002` (Internal)

4.  **Join Service (`join-service`)**:
    -   Consumes completion events (`post-sobel`).
    -   Tracks progress in Redis.
    -   When all fragments are ready, downloads them, orchestrates stitching, and stores the final result.
    -   URL: `http://localhost:9003` (Internal)

## Tech Stack

-   **Language**: Python 3.12+
-   **Framework**: FastAPI
-   **Package Manager**: `uv`
-   **Messaging**: RabbitMQ (aio-pika)
-   **State**: Redis
-   **Storage**: Google Cloud Storage
-   **Containerization**: Docker & Docker Compose

## Requirements

-   Docker & Docker Compose
-   Google Cloud Credentials (`credentials.json` in root)

## Running the Project

1.  Place your Google Cloud Service Account credentials in `credentials.json` at the root of the project.
2.  Create a `.env` file (optional, defaults in `docker-compose.yml` should work for dev).
3.  Run with Docker Compose:

    ```bash
    docker-compose up --build
    ```

## Development

Each service is a standardized `uv` project. To work on a service locally:

```bash
cd <service-name>
uv sync
uv run poe dev
```

## API Usage

### Status
`GET http://localhost:9000/api/status`

### Submit Image
`POST http://localhost:9000/api/sobel`
- Form Data: `image` (file)

### Check Result
`GET http://localhost:9000/api/result/<TASK_ID>`
