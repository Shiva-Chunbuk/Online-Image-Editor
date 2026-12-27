import unittest

import numpy as np

from filters import adjust, auto_enhance, blur_faces, inpaint, preset


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.rgb = np.random.default_rng(8).integers(256, size=(21, 33, 3), dtype=np.uint8)

    def test_zero_vignette_and_midpoint_contrast(self):
        np.testing.assert_array_equal(adjust(self.rgb, vignette=0), self.rgb)
        strip = np.array([[[64, 128, 192]]], dtype=np.uint8)
        np.testing.assert_array_equal(adjust(strip, contrast=100), [[[0, 128, 255]]])
        np.testing.assert_array_equal(adjust(strip, brightness=-100), [[[0, 28, 92]]])

    def test_vignette_darkens_corners(self):
        out = adjust(np.full_like(self.rgb, 200), vignette=100)
        self.assertEqual(out[10, 16, 0], 200)
        self.assertLess(out[0, 0, 0], 100)

    def test_color_and_detail_adjustments(self):
        gray = np.full_like(self.rgb, 128)
        self.assertGreater(adjust(gray, warmth=50)[0, 0, 0], 128)
        self.assertLess(adjust(gray, warmth=50)[0, 0, 2], 128)
        mono = adjust(self.rgb, saturation=-100)
        np.testing.assert_array_equal(mono[:, :, 0], mono[:, :, 2])
        self.assertLess(adjust(self.rgb, blur=45).std(), self.rgb.std())
        self.assertGreater(adjust(self.rgb, sharpness=70).std(), self.rgb.std())

    def test_all_presets_and_blending(self):
        before = self.rgb.copy()
        self.assertTrue(np.array_equal(preset(self.rgb, "original"), before))
        for name in ("mono", "sepia", "sketch", "cinema", "vivid", "fade", "golden"):
            with self.subTest(preset=name):
                out = preset(self.rgb, name)
                self.assertEqual(out.dtype, np.uint8)
                self.assertEqual(out.shape, self.rgb.shape)
                self.assertFalse(np.array_equal(out, before))
                np.testing.assert_array_equal(preset(self.rgb, name, 0), before)
                np.testing.assert_allclose(preset(self.rgb, name, 50),
                                           (before.astype(float) + out) / 2, atol=.5)
        np.testing.assert_array_equal(self.rgb, before)

    def test_auto_enhance(self):
        before = self.rgb.copy()
        out = auto_enhance(self.rgb)
        self.assertEqual(out.dtype, before.dtype)
        self.assertEqual(out.shape, before.shape)
        self.assertFalse(np.array_equal(out, before))
        np.testing.assert_array_equal(self.rgb, before)

    def test_faces_clipped_to_edges(self):
        before = self.rgb.copy()
        out = blur_faces(self.rgb, [(-4, -4, 14, 14), (-40, 1, 10, 10)])
        self.assertLess(out[:10, :10].std(), before[:10, :10].std())
        np.testing.assert_array_equal(out[10:], before[10:])
        np.testing.assert_array_equal(out[:, 10:], before[:, 10:])
        np.testing.assert_array_equal(self.rgb, before)

    def test_inpaint_brush_mask(self):
        rgb = np.full_like(self.rgb, 125)
        mask = np.zeros(rgb.shape[:2], dtype=np.uint8)
        mask[8:11, 8:11] = 255
        rgb[mask > 0] = 0
        out = inpaint(rgb, mask)
        np.testing.assert_allclose(out, 125, atol=4)
        np.testing.assert_array_equal(out[mask == 0], rgb[mask == 0])
        np.testing.assert_array_equal(inpaint(rgb, mask * 0), rgb)
        with self.assertRaises(ValueError):
            inpaint(rgb, np.ones_like(mask))
        with self.assertRaises(ValueError):
            inpaint(rgb, mask[1:])
