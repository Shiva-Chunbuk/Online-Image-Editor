"""Image processing and per-session edit history."""

import base64
import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageOps

import filters
import vision

ROOT = Path(__file__).resolve().parent
FORMATS = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}
PRESETS = ("original", "vivid", "cinema", "golden", "fade", "mono", "sepia", "sketch")
MAX_PIXELS = 16_000_000
MB = 1024 ** 2
cv2.setNumThreads(2)


def check_size(w, h):
    if min(w, h) < 1 or max(w, h) > 16383 or w * h > MAX_PIXELS:
        raise ValueError("Keep the result within 16 MP and each side within 16,383 px.")


def read_upload(data):
    if len(data) > 20 * MB:
        raise ValueError("Choose a file up to 15 MB.")
    raw = base64.b64decode(data, validate=True)
    with Image.open(BytesIO(raw), formats=list(FORMATS.values())) as photo:
        check_size(*photo.size)
        if getattr(photo, "is_animated", False):
            raise ValueError("Choose a still image.")
        mode = "RGBA" if photo.has_transparency_data else "RGB"
        return ImageOps.exif_transpose(photo).convert(mode)


def encode(photo, fmt="png", quality=90):
    if fmt == "jpg" and photo.mode == "RGBA":
        flat = Image.new("RGB", photo.size, "white")
        flat.paste(photo, mask=photo.getchannel("A"))
        photo = flat
    output = BytesIO()
    photo.save(output, FORMATS[fmt], quality=int(quality), compress_level=2, exif=b"")
    return output.getvalue()


def b64(data):
    return base64.b64encode(data).decode("ascii")


def scaled(photo, side):
    small = photo.copy()
    small.thumbnail((side, side), Image.Resampling.LANCZOS)
    return small


def display(photo, quality=92):
    fmt = "webp" if photo.mode == "RGBA" else "jpg"
    return "data:image/" + FORMATS[fmt].lower() + ";base64," + b64(encode(photo, fmt, quality))


def transform(photo, action, opt):
    if action == "rotate":
        return photo.transpose(Image.Transpose.ROTATE_270 if opt["right"] else Image.Transpose.ROTATE_90)
    if action == "flip":
        return ImageOps.mirror(photo) if opt["horizontal"] else ImageOps.flip(photo)
    if action == "crop":
        box = [round(v * s) for v, s in zip(opt["box"], photo.size * 2)]
        x, y, r, b = box
        if not (0 <= x < r <= photo.width and 0 <= y < b <= photo.height):
            raise ValueError("Drag a larger crop on the photo.")
        return photo.crop(box)
    if action == "resize":
        size = int(opt["width"]), int(opt["height"])
        check_size(*size)
        return photo.resize(size, Image.Resampling.LANCZOS)

    rgb = np.asarray(photo.convert("RGB"))
    alpha = photo.getchannel("A") if photo.mode == "RGBA" else None
    if action == "adjust":
        rgb = filters.preset(rgb, opt.get("preset", "original"), opt.get("intensity", 100))
        rgb = filters.adjust(rgb, **opt.get("values", {}))
    elif action == "enhance":
        rgb = filters.auto_enhance(rgb)
    elif action == "faces":
        boxes = vision.faces(rgb)
        if not boxes:
            raise ValueError("No faces detected. Check the photo before sharing.")
        rgb = filters.blur_faces(rgb, boxes, opt.get("strength", 80))
    elif action in ("cutout", "mask"):
        mask = Image.fromarray(vision.foreground(rgb))
        alpha = ImageChops.multiply(mask, alpha) if alpha else mask
        if action == "mask":
            return alpha.convert("RGB")
    elif action == "upscale":
        factor = int(opt["factor"])
        check_size(photo.width * factor, photo.height * factor)
        rgb = vision.upscale(rgb, factor)
        if alpha:
            alpha = alpha.resize(rgb.shape[1::-1], Image.Resampling.LANCZOS)
    elif action == "erase":
        brush = read_upload(opt["brush"]).getchannel("A").resize(photo.size, Image.Resampling.NEAREST)
        rgb = filters.inpaint(rgb, np.asarray(brush))
    else:
        raise ValueError("Unknown edit.")
    out = Image.fromarray(rgb)
    if alpha:
        out.putalpha(alpha)
    return out


def batch(opt):
    files = opt["files"]
    if not 1 <= len(files) <= 10 or sum(len(f["data"]) for f in files) > 40 * MB:
        raise ValueError("Choose up to 10 photos, 30 MB in total.")
    result = BytesIO()
    fmt = opt["format"]
    with ZipFile(result, "w") as archive:
        for i, file in enumerate(files, start=1):
            photo = read_upload(file["data"])
            if opt.get("side"):
                photo = scaled(photo, min(16383, max(1, int(opt["side"]))))
            if opt.get("enhance"):
                photo = transform(photo, "enhance", {})
            photo = transform(photo, "adjust", opt)
            stem = re.sub(r"[^\w -]", "_", Path(file["name"]).stem)[:80]
            archive.writestr(f"{i:02d}-{stem}.{fmt}", encode(photo, fmt, opt["quality"]))
            if result.tell() > 60 * MB:
                raise ValueError("ZIP exceeds 60 MB. Resize the batch or select fewer files.")
    return b64(result.getvalue())


class Editor:
    def __init__(self):
        self.load(Image.open(ROOT / "alpine.jpg").convert("RGB"), "alpine.jpg")

    def load(self, photo, name):
        self.name = name
        self.original = encode(photo)
        self.history = [self.original]
        self.index = 0
        self.photo = photo

    def commit(self, photo):
        self.history[self.index + 1:] = [encode(photo)]
        while len(self.history) > 18 or (len(self.history) > 2 and sum(map(len, self.history)) > 64 * MB):
            self.history.pop(0)
        self.index = len(self.history) - 1
        self.photo = photo

    def view(self, opened=False):
        small = scaled(self.photo, 1800)
        thumb = scaled(small, 200)
        looks = {name: display(transform(thumb, "adjust", {"preset": name}), 84) for name in PRESETS}
        return dict(name=self.name, size=self.photo.size, image=display(small), looks=looks,
                    undo=self.index > 0, redo=self.index + 1 < len(self.history),
                    edited=self.history[self.index] != self.original, opened=opened)

    def run(self, request):
        action = request["action"]
        if action == "preview":
            preview = transform(scaled(self.photo, 1400), "adjust", request)
            return {"preview": display(preview)}
        if action == "export":
            return {"file": b64(encode(self.photo, request["format"], request["quality"]))}
        if action == "batch":
            return {"file": batch(request)}
        if action == "open":
            self.load(read_upload(request["data"]), request["name"])
        elif action == "sample":
            file = "sample.jpg" if request["portrait"] else "alpine.jpg"
            with Image.open(ROOT / file) as photo:
                size = 1200 if request["portrait"] else 1600
                self.load(scaled(ImageOps.exif_transpose(photo), size).convert("RGB"), file)
        elif action in ("undo", "redo"):
            index = self.index + (1 if action == "redo" else -1)
            if 0 <= index < len(self.history):
                self.index = index
                self.photo = Image.open(BytesIO(self.history[index])).copy()
        elif action == "reset":
            self.commit(Image.open(BytesIO(self.original)).copy())
        else:
            self.commit(transform(self.photo, action, request))
        return self.view(opened=action in ("open", "sample"))
