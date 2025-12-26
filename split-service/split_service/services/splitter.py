"""Image splitting service."""

import uuid

import cv2  # type: ignore
import numpy as np


def generate_random_name() -> str:
    """Generate a random filename."""
    return f"{uuid.uuid4()}.png"


def split_image_data(
    image_bytes: bytes, fragments_count: int
) -> list[tuple[str, bytes]]:
    """
    Split image bytes into horizontal strips.

    Args:
        image_bytes: Raw bytes of the image.
        fragments_count: Number of fragments to create.

    Returns:
        list[tuple[str, bytes]]: List of (filename, image_bytes) tuples.

    Raises:
        ValueError: If image cannot be decoded.
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not decode image")

    img_height = image.shape[0]

    fragment_height = img_height // fragments_count
    fragments = []

    for i in range(fragments_count):
        start_row = i * fragment_height
        if i == fragments_count - 1:
            end_row = img_height
        else:
            end_row = (i + 1) * fragment_height

        fragment = image[start_row:end_row, :]

        success, encoded_image = cv2.imencode(".png", fragment)
        if not success:
            continue

        fragment_bytes = encoded_image.tobytes()
        fragment_name = generate_random_name()

        fragments.append((fragment_name, fragment_bytes))

    return fragments
