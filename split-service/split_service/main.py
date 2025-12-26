"""Entry point for the split service."""

import uvicorn



def main() -> None:
    """Run the service."""
    uvicorn.run(
        "split_service.api.app:app",
        reload=True,
        host="0.0.0.0",
        port=9001,
    )


if __name__ == "__main__":
    main()
