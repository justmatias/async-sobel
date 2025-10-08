import os

import cv2
import numpy as np


def join_image(fragments, task_id):
    fragment_images = [cv2.imread(os.path.join(
        os.getcwd(), "tmp", "fragments", fragment)) for fragment in fragments]

    height, width, channels = fragment_images[0].shape
    num_fragments = len(fragments)

    joined_image = np.zeros(
        (height * num_fragments, width, channels), dtype=np.uint8)

    for i in range(num_fragments):
        fragment = fragment_images[i]
        joined_image[i*height: (i+1)*height, :] = fragment

    if not os.path.exists('tmp/results'):
        os.makedirs('tmp/results')

    path = os.path.join('tmp', "results", f"{task_id}.png")
    cv2.imwrite(path, joined_image)
