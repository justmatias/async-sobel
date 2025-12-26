"""Image join processor."""

import cv2  # type: ignore
import numpy as np


def join_images(fragments_data: list[bytes]) -> bytes:
    """
    Join multiple image fragments vertically.

    Args:
        fragments_data: List of image raw bytes.

    Returns:
        bytes: Joined image bytes (PNG).

    Raises:
        ValueError: If no images or encoding fails.
    """
    images = []
    for data in fragments_data:
        nparr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is not None:
            images.append(img)

    if not images:
        raise ValueError("No images to join")

    joined = cv2.vconcat(images)

    success, encoded_image = cv2.imencode(".png", joined)
    if not success:
        raise ValueError("Could not encode joined image")

    return encoded_image.tobytes()  # type: ignore
