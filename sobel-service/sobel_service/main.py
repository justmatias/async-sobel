"""Entry point for sobel service."""

import uvicorn


def main() -> None:
    """Run the service."""
    uvicorn.run(
        "sobel_service.api.app:app",
        host="0.0.0.0",
        port=9002,
    )


if __name__ == "__main__":
    main()
