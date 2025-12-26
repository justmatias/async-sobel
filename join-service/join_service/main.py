"""Entry point for join service."""

import uvicorn


def main() -> None:
    """Run the service."""
    uvicorn.run(
        "join_service.api.app:app",
        host="0.0.0.0",
        port=9003,
    )


if __name__ == "__main__":
    main()
