
import os

import cv2
import numpy as np


def filter_image(fragment):
    imagen = cv2.imread(os.path.join(os.getcwd(), "tmp", "pre", fragment))

    if imagen is None:
        print(f"Error al procesar la imagen")
        exit()

    imagen_gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

    sobel_x = cv2.Sobel(imagen_gris, cv2.CV_64F, 1, 0, ksize=5)

    sobel_y = cv2.Sobel(imagen_gris, cv2.CV_64F, 0, 1, ksize=5)

    magnitud = np.sqrt(sobel_x**2 + sobel_y**2)

    magnitud = np.uint8(255 * magnitud / np.max(magnitud))

    if not os.path.exists('tmp/post'):
        os.makedirs('tmp/post')

    path = os.path.join(os.getcwd(), "tmp", "post", fragment)
    cv2.imwrite(path, magnitud)
