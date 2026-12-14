"""Контуры с помощью фильтра Собеля."""

import cv2
import numpy as np


def gradients(gray):
    pixels = np.array(gray)
    dx = cv2.Sobel(pixels, cv2.CV_32F, 1, 0)
    dy = cv2.Sobel(pixels, cv2.CV_32F, 0, 1)
    return dx, dy


def edge_char(dx, dy, default):
    # Градиент показывает, куда растёт яркость. Граница перпендикулярна ему.
    if abs(dx) + abs(dy) < 180:
        return default
    if abs(dx) > 2 * abs(dy):
        return "|"
    if abs(dy) > 2 * abs(dx):
        return "-"
    if dx * dy > 0:
        return "/"
    return "\\"
