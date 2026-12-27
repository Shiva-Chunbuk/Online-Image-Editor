import unittest
from base64 import b64decode
from io import BytesIO
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from PIL import Image

from editor import Editor, b64, batch, encode, read_upload, transform


class EditorTests(unittest.TestCase):
    def setUp(self):
        self.photo = Image.new("RGBA", (16, 8), (120, 80, 40, 128))

    def test_export_formats_and_alpha(self):
        for fmt, magic in (("png", b"\x89PNG\r\n\x1a\n"), ("webp", b"RIFF")):
            raw = encode(self.photo, fmt)
            self.assertTrue(raw.startswith(magic))
            if fmt == "webp":
                self.assertEqual(raw[8:12], b"WEBP")
            photo = read_upload(b64(raw))
            np.testing.assert_array_equal(photo.getchannel("A"), self.photo.getchannel("A"))
        self.photo.putalpha(0)
        raw = encode(self.photo, "jpg")
        self.assertTrue(raw.startswith(b"\xff\xd8\xff"))
        self.assertEqual(read_upload(b64(raw)).getpixel((0, 0)), (255, 255, 255))

    def test_upload_orientation_and_invalid_files(self):
        data = BytesIO()
        exif = Image.Exif()
        exif[274] = 6
        self.photo.convert("RGB").save(data, "JPEG", exif=exif)
        self.assertEqual(read_upload(b64(data.getvalue())).size, (8, 16))
        for bad in ("%%%", b64(b"not a photo")):
            with self.assertRaises((OSError, ValueError)):
                read_upload(bad)

    def test_geometry(self):
        self.photo.putpixel((4, 2), (1, 2, 3, 4))
        cropped = transform(self.photo, "crop", {"box": [.25, .25, .75, .75]})
        self.assertEqual(cropped.size, (8, 4))
        rotated = transform(cropped, "rotate", {"right": True})
        self.assertEqual(rotated.size, (4, 8))
        self.assertEqual(rotated.getpixel((3, 0)), (1, 2, 3, 4))
        self.assertEqual(transform(rotated, "resize", dict(width=2, height=3)).size, (2, 3))
        with self.assertRaises(ValueError):
            transform(self.photo, "crop", {"box": [0, 0, .001, 1]})
        with self.assertRaises(ValueError):
            transform(self.photo, "resize", dict(width=4001, height=4000))

    @patch("editor.vision.foreground", return_value=np.full((8, 16), 128, np.uint8))
    def test_cutout_combines_existing_alpha(self, _):
        cutout = transform(self.photo, "cutout", {})
        self.assertEqual(cutout.getpixel((0, 0)), (120, 80, 40, 64))
        mask = transform(self.photo, "mask", {})
        self.assertEqual(mask.getpixel((0, 0)), (64, 64, 64))

    def test_erase_resizes_brush_and_keeps_alpha(self):
        self.photo.paste((0, 0, 0, 128), (6, 2, 10, 6))
        brush = Image.new("RGBA", (8, 4))
        brush.paste("red", (3, 1, 5, 3))
        out = transform(self.photo, "erase", {"brush": b64(encode(brush))})
        self.assertAlmostEqual(out.getpixel((8, 4))[0], 120, delta=5)
        np.testing.assert_array_equal(out.getchannel("A"), self.photo.getchannel("A"))

    def test_history_and_preview(self):
        editor = Editor()
        editor.run(dict(action="open", name="photo.png", data=b64(encode(self.photo))))
        editor.run(dict(action="preview", preset="mono"))
        self.assertEqual(len(editor.history), 1)
        editor.run(dict(action="rotate", right=True))
        self.assertTrue(editor.run(dict(action="undo"))["redo"])
        self.assertEqual(editor.photo, self.photo)
        self.assertEqual(editor.run(dict(action="redo"))["size"], (8, 16))
        editor.run(dict(action="undo"))
        self.assertFalse(editor.run(dict(action="adjust", preset="mono"))["redo"])
        self.assertFalse(editor.run(dict(action="reset"))["edited"])

    def test_batch_handles_duplicate_names_and_limits(self):
        file = dict(name="../photo.jpg", data=b64(encode(self.photo)))
        opts = dict(files=[file, file], format="png", quality=90, side=8, preset="mono")
        with ZipFile(BytesIO(b64decode(batch(opts)))) as archive:
            self.assertEqual(archive.namelist(), ["01-photo.png", "02-photo.png"])
            photo = read_upload(b64(archive.read("01-photo.png")))
            self.assertEqual(photo.size, (8, 4))
            self.assertEqual(len(set(photo.getpixel((0, 0))[:3])), 1)
        with self.assertRaises(ValueError):
            batch(dict(opts, files=[file] * 11))
