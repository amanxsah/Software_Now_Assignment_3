import os
from typing import Optional

import cv2
import numpy as np

from .history import ImageHistory


class ImageDocument:
    """Encapsulates image data, file path, and history management."""

    def __init__(self):
        self.filepath: Optional[str] = None
        self.image: Optional[np.ndarray] = None
        self._original_image: Optional[np.ndarray] = None
        self.history = ImageHistory(limit=30)
        self.dirty: bool = False

    def open(self, path: str) -> np.ndarray:
        image = cv2.imread(path)
        if image is None:
            raise ValueError("Unsupported or corrupted image file.")
        self.filepath = path
        self.image = image
        self._original_image = np.copy(image)
        self.history.clear()
        self.history.push(self.image)
        self.dirty = False
        return self.image

    def save(self, path: Optional[str] = None):
        if self.image is None:
            raise ValueError("No image to save.")
        target = path or self.filepath
        if not target:
            raise ValueError("No target path specified.")
        if not cv2.imwrite(target, self.image):
            raise IOError("Failed to save image.")
        self.filepath = target
        self.dirty = False

    def update_image(self, new_image: np.ndarray):
        if new_image is None:
            return
        self.image = new_image
        self.history.push(self.image)
        self.dirty = True

    def reset(self):
        """Revert to the originally opened image."""
        if self._original_image is None:
            return self.image
        self.image = np.copy(self._original_image)
        self.history.clear()
        self.history.push(self.image)
        self.dirty = False
        return self.image

    def undo(self):
        if self.image is None:
            return self.image
        previous = self.history.undo(self.image)
        if previous is not None:
            self.image = previous
            self.dirty = True
        return self.image

    def redo(self):
        if self.image is None:
            return self.image
        next_image = self.history.redo(self.image)
        if next_image is not None:
            self.image = next_image
            self.dirty = True
        return self.image

    @property
    def filename(self) -> str:
        return os.path.basename(self.filepath) if self.filepath else "Untitled"

    @property
    def dimensions(self) -> str:
        if self.image is None:
            return "No image loaded"
        h, w = self.image.shape[:2]
        return f"{w} x {h}"
