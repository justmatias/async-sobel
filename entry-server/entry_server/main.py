"""Entry point for the entry server application."""

import uvicorn

from entry_server.settings import settings


def main() -> None:
    """Run the uvicorn server."""
    uvicorn.run(
        "entry_server.api.app:app",
        reload=True,
        host=settings.HOST,
        port=settings.PORT,
    )


if __name__ == "__main__":
    main()
