import cv2
import numpy as np


class ImageProcessor:
    """Stateless collection of image processing helpers."""

    @staticmethod
    def to_grayscale(image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    @staticmethod
    def blur(image: np.ndarray, ksize: int) -> np.ndarray:
        ksize = max(1, ksize | 1)  # ensure odd and at least 1
        return cv2.GaussianBlur(image, (ksize, ksize), 0)

    @staticmethod
    def edges(image: np.ndarray, low: int = 100, high: int = 200) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, low, high)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    @staticmethod
    def adjust_brightness_contrast(image: np.ndarray, brightness: int = 0, contrast: float = 1.0) -> np.ndarray:
        # brightness is beta (-100 to 100), contrast is alpha (0.5 to 2.0 typical)
        adjusted = cv2.convertScaleAbs(image, alpha=contrast, beta=brightness)
        return adjusted

    @staticmethod
    def rotate(image: np.ndarray, angle: int) -> np.ndarray:
        angle = angle % 360
        if angle == 90:
            return cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
        if angle == 180:
            return cv2.rotate(image, cv2.ROTATE_180)
        if angle == 270:
            return cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        return image

    @staticmethod
    def flip(image: np.ndarray, mode: str) -> np.ndarray:
        if mode == "horizontal":
            return cv2.flip(image, 1)
        if mode == "vertical":
            return cv2.flip(image, 0)
        return image

    @staticmethod
    def resize(image: np.ndarray, width: int | None = None, height: int | None = None, scale: float | None = None) -> np.ndarray:
        h, w = image.shape[:2]
        if scale:
            width = int(w * scale)
            height = int(h * scale)
        elif width is None or height is None:
            return image
        return cv2.resize(image, (max(1, width), max(1, height)), interpolation=cv2.INTER_AREA)
