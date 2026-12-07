"""Tests for preview image processing."""

import unittest

import numpy as np

from astro_assist.camera.preview_processor import PreviewProcessor


class PreviewProcessorTests(unittest.TestCase):
    """Test zoom and focus processing."""

    def setUp(self) -> None:
        self.processor = PreviewProcessor()
        self.frame = np.zeros((120, 160, 3), dtype=np.uint8)

        # Add a detailed pattern to give focus calculations real edges.
        self.frame[30:90, 40:120] = 255

    def test_zoom_one_returns_original_dimensions(self) -> None:
        result = self.processor.crop_for_zoom(self.frame, 1.0)

        self.assertEqual(result.shape, self.frame.shape)
        np.testing.assert_array_equal(result, self.frame)

    def test_zoom_preserves_output_dimensions(self) -> None:
        result = self.processor.crop_for_zoom(self.frame, 2.0)

        self.assertEqual(result.shape, self.frame.shape)

    def test_zoom_clamps_to_supported_range(self) -> None:
        self.assertEqual(
            self.processor.clamp_zoom(0.5),
            PreviewProcessor.MIN_ZOOM,
        )
        self.assertEqual(
            self.processor.clamp_zoom(10.0),
            PreviewProcessor.MAX_ZOOM,
        )

    def test_zoom_does_not_modify_original_frame(self) -> None:
        original = self.frame.copy()

        self.processor.crop_for_zoom(self.frame, 2.0)

        np.testing.assert_array_equal(self.frame, original)

    def test_focus_score_is_non_negative(self) -> None:
        score = self.processor.calculate_focus_score(self.frame)

        self.assertGreaterEqual(score, 0.0)

    def test_detailed_image_has_higher_score_than_blank_image(self) -> None:
        blank = np.zeros_like(self.frame)

        detailed_score = self.processor.calculate_focus_score(self.frame)
        blank_score = self.processor.calculate_focus_score(blank)

        self.assertGreater(detailed_score, blank_score)

    def test_focus_peaking_preserves_dimensions(self) -> None:
        result = self.processor.apply_focus_peaking(self.frame)

        self.assertEqual(result.shape, self.frame.shape)

    def test_focus_peaking_does_not_modify_original(self) -> None:
        original = self.frame.copy()

        self.processor.apply_focus_peaking(self.frame)

        np.testing.assert_array_equal(self.frame, original)

    def test_process_returns_frame_and_score(self) -> None:
        result, score = self.processor.process(
            self.frame,
            zoom=1.5,
            focus_peaking=True,
        )

        self.assertEqual(result.shape, self.frame.shape)
        self.assertIsInstance(score, float)

    def test_invalid_frame_dimensions_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.processor.process(np.zeros((100, 100), dtype=np.uint8))

    def test_invalid_frame_type_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            self.processor.process("not an image")  # type: ignore[arg-type]

    def test_empty_frame_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.processor.process(np.empty((0, 0, 3), dtype=np.uint8))

    def test_non_uint8_frame_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.processor.process(np.zeros((20, 20, 3), dtype=np.float32))

    def test_negative_focus_threshold_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            PreviewProcessor(focus_threshold=-1.0)


if __name__ == "__main__":
    unittest.main()
