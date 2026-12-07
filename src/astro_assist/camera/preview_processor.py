"""Image processing utilities for the live camera preview."""

from __future__ import annotations

import cv2
import numpy as np


class PreviewProcessor:
    """Process display copies of camera frames without modifying originals."""

    MIN_ZOOM = 1.0
    MAX_ZOOM = 4.0
    ZOOM_STEP = 0.25

    def __init__(self, focus_threshold: float = 35.0) -> None:
        if focus_threshold < 0:
            raise ValueError("Focus threshold cannot be negative.")

        self.focus_threshold = float(focus_threshold)

    @classmethod
    def clamp_zoom(cls, zoom: float) -> float:
        """Constrain zoom to the supported range."""
        return max(cls.MIN_ZOOM, min(float(zoom), cls.MAX_ZOOM))

    def crop_for_zoom(
        self,
        frame: np.ndarray,
        zoom: float,
    ) -> np.ndarray:
        """Return a centered crop representing the requested zoom."""
        self._validate_frame(frame)

        zoom = self.clamp_zoom(zoom)

        if zoom == 1.0:
            return frame.copy()

        height, width = frame.shape[:2]
        crop_width = max(1, int(width / zoom))
        crop_height = max(1, int(height / zoom))

        left = (width - crop_width) // 2
        top = (height - crop_height) // 2

        cropped = frame[
            top : top + crop_height,
            left : left + crop_width,
        ]

        return cv2.resize(
            cropped,
            (width, height),
            interpolation=cv2.INTER_LINEAR,
        )

    @staticmethod
    def calculate_focus_score(frame: np.ndarray) -> float:
        """Return a relative sharpness score using Laplacian variance."""
        PreviewProcessor._validate_frame(frame)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)

        return float(laplacian.var())

    def apply_focus_peaking(self, frame: np.ndarray) -> np.ndarray:
        """Highlight high-contrast edges in a display copy."""
        self._validate_frame(frame)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Laplacian(gray, cv2.CV_16S, ksize=3)
        edges = cv2.convertScaleAbs(edges)

        mask = edges >= self.focus_threshold

        if not np.any(mask):
            return frame.copy()

        result = frame.copy()
        highlight = np.zeros_like(result)
        highlight[:, :] = (0, 255, 0)

        blended = cv2.addWeighted(
            result,
            0.45,
            highlight,
            0.55,
            0,
        )

        result[mask] = blended[mask]
        return result

    def process(
        self,
        frame: np.ndarray,
        zoom: float = 1.0,
        focus_peaking: bool = False,
    ) -> tuple[np.ndarray, float]:
        """Create a processed preview and calculate its focus score."""
        zoomed = self.crop_for_zoom(frame, zoom)
        focus_score = self.calculate_focus_score(zoomed)

        if focus_peaking:
            zoomed = self.apply_focus_peaking(zoomed)

        return zoomed, focus_score

    @staticmethod
    def _validate_frame(frame: np.ndarray) -> None:
        """Reject invalid or unsupported image arrays."""
        if not isinstance(frame, np.ndarray):
            raise TypeError("Frame must be a NumPy array.")

        if frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError("Frame must be a three-channel BGR image.")

        if frame.size == 0:
            raise ValueError("Frame cannot be empty.")

        if frame.dtype != np.uint8:
            raise ValueError("Frame must use uint8 pixel values.")
