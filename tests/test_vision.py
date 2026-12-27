import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PIL import Image

import vision


class VisionTests(unittest.TestCase):
    def test_reject_corrupt_download(self):
        with TemporaryDirectory() as folder, patch.object(vision, "CACHE", Path(folder)):
            with patch.object(vision, "urlopen", return_value=BytesIO(b"bad data")):
                with self.assertRaises(RuntimeError):
                    vision._path("deploy.prototxt")
            self.assertFalse((vision.CACHE / "deploy.prototxt").exists())

    @patch("vision._model")
    def test_clip_faces_and_drop_invalid_boxes(self, model):
        model.return_value.forward.return_value = np.array([
            [0, 1, .95, -.1, .2, .7, 1.3],
            [0, 1, .99, .2, .4, .1, .8],
            [0, 1, .15, .1, .1, .8, .8],
        ])[None, None]
        photo = np.zeros((100, 200, 3), dtype=np.uint8)
        self.assertEqual(vision.faces(photo), [(0, 20, 140, 80)])

    def test_invalid_scale(self):
        with self.assertRaises(ValueError):
            vision.upscale(np.zeros((5, 7, 3), dtype=np.uint8), 3)


@unittest.skipUnless(all((vision.CACHE / name).is_file() for name in vision.MODELS),
                     "Run python vision.py to download the models.")
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Image.open(vision.ROOT / "sample.jpg") as image:
            image.thumbnail((640, 640))
            cls.rgb = np.array(image.convert("RGB"))

    def test_group_photo(self):
        self.assertGreater(len(vision.faces(self.rgb)), 1)
        mask = vision.foreground(self.rgb)
        self.assertEqual(mask.shape, self.rgb.shape[:2])
        self.assertEqual(mask.dtype, np.uint8)
        self.assertLess(mask.min(), 32)
        self.assertGreater(mask.max(), 223)

    def test_blank_image(self):
        blank = np.zeros((60, 90, 3), dtype=np.uint8)
        self.assertFalse(vision.faces(blank))
        self.assertLess(vision.foreground(blank).max(), 32)

    def test_tiled_upscaling_matches_whole_image(self):
        photo = self.rgb[111:385, :281]
        for factor in (2, 4):
            with self.subTest(factor=factor):
                tiled = vision.upscale(photo, factor)
                whole = vision._model(factor).upsample(photo[:, :, ::-1])
                self.assertEqual(tiled.shape, (274 * factor, 281 * factor, 3))
                self.assertEqual(tiled.dtype, np.uint8)
                np.testing.assert_allclose(tiled, whole[:, :, ::-1], atol=2)
