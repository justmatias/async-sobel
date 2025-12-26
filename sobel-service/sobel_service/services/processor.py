"""Sobel filter processor."""

import cv2  # type: ignore
import numpy as np


def apply_sobel(image_bytes: bytes) -> bytes:
    """
    Apply Sobel filter to image bytes.

    Args:
        image_bytes: The raw image bytes.

    Returns:
        bytes: The processed image bytes (PNG).

    Raises:
        ValueError: If decoding or encoding fails.
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not decode image")

    imagen_gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    sobel_x = cv2.Sobel(imagen_gris, cv2.CV_64F, 1, 0, ksize=5)
    sobel_y = cv2.Sobel(imagen_gris, cv2.CV_64F, 0, 1, ksize=5)
    magnitud = np.sqrt(sobel_x**2 + sobel_y**2)

    max_val = np.max(magnitud)
    if max_val > 0:
        magnitud = np.uint8(255 * magnitud / max_val)
    else:
        magnitud = np.uint8(magnitud)

    success, encoded_image = cv2.imencode(".png", magnitud)
    if not success:
        raise ValueError("Could not encode image")

    return encoded_image.tobytes()  # type: ignore
