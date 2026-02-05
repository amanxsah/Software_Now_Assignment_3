import numpy as np


class ImageHistory:
    """Encapsulates undo/redo stacks for image states."""

    def __init__(self, limit: int = 20):
        self.limit = limit
        self._undo_stack: list[np.ndarray] = []
        self._redo_stack: list[np.ndarray] = []

    def clear(self):
        self._undo_stack.clear()
        self._redo_stack.clear()

    def push(self, image: np.ndarray | None):
        """Push a new state onto the undo stack and clear redo."""
        if image is None:
            return
        self._undo_stack.append(np.copy(image))
        if len(self._undo_stack) > self.limit:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self, current_image: np.ndarray | None) -> np.ndarray | None:
        if not self._undo_stack or current_image is None:
            return current_image
        self._redo_stack.append(np.copy(current_image))
        return self._undo_stack.pop()

    def redo(self, current_image: np.ndarray | None) -> np.ndarray | None:
        if not self._redo_stack or current_image is None:
            return current_image
        self._undo_stack.append(np.copy(current_image))
        return self._redo_stack.pop()
