"""CPU inference on RGB arrays. Only the model files are downloaded."""

import hashlib
import threading
from functools import lru_cache
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".models"
FSRCNN = "https://raw.githubusercontent.com/Saafke/FSRCNN_Tensorflow/6a4812c4ef1c4f5947d79beafa32a05a6eb4a94d/models/"
MODELS = {
    "deploy.prototxt": (
        "https://raw.githubusercontent.com/opencv/opencv/4.10.0/samples/dnn/face_detector/deploy.prototxt",
        "dcd661dc48fc9de0a341db1f666a2164ea63a67265c7f779bc12d6b3f2fa67e9",
    ),
    "u2netp.onnx": (
        "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx",
        "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8",
    ),
    "FSRCNN_x2.pb": (FSRCNN + "FSRCNN_x2.pb", "366b33f0084c7b3f2bf6724f0a2c77bca94fcec9d7b6d72389d330073b380d5c"),
    "FSRCNN_x4.pb": (FSRCNN + "FSRCNN_x4.pb", "5c68d18db561aed8ead4ffedf1b897ea615baaf60ebf6c35f8e641f8fa4a21bf"),
}
_lock = threading.Lock()


def _path(name):
    path = CACHE / name
    url, checksum = MODELS[name]
    if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == checksum:
        return str(path)
    try:
        with urlopen(url, timeout=30) as response:
            data = response.read(5_000_000)
        if hashlib.sha256(data).hexdigest() != checksum:
            raise OSError("Invalid model file")
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(data)
    except (OSError, HTTPException) as error:
        raise RuntimeError(f"Could not load {name}. Check your connection or install the model in .models/.") from error
    return str(path)


@lru_cache(maxsize=4)
def _model(name):
    if name == "foreground":
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        return ort.InferenceSession(_path("u2netp.onnx"), options, providers=["CPUExecutionProvider"])
    if name == "faces":
        weights = ROOT / "res10_300x300_ssd_iter_140000_fp16.caffemodel"
        return cv2.dnn.readNetFromCaffe(_path("deploy.prototxt"), str(weights))
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(_path(f"FSRCNN_x{name}.pb"))
    sr.setModel("fsrcnn", name)
    return sr


def foreground(rgb):
    """Return a soft foreground mask at the input resolution."""
    small = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_AREA).astype(np.float32)
    small /= max(small.max(), 1)
    small -= (0.485, 0.456, 0.406)
    small /= (0.229, 0.224, 0.225)
    with _lock:
        model = _model("foreground")
        inputs = {model.get_inputs()[0].name: small.transpose(2, 0, 1)[None]}
        mask = model.run([model.get_outputs()[0].name], inputs)[0][0, 0]
    mask = cv2.convertScaleAbs(mask, alpha=255)
    return cv2.resize(mask, rgb.shape[1::-1], interpolation=cv2.INTER_CUBIC)


def faces(rgb):
    """Find faces as (left, top, width, height) boxes clipped to the photo."""
    h, w = rgb.shape[:2]
    blob = cv2.dnn.blobFromImage(rgb, 1, (300, 300), (104, 177, 123), swapRB=True)
    with _lock:
        model = _model("faces")
        model.setInput(blob)
        detections = model.forward()[0, 0]
    boxes = []
    for row in detections[detections[:, 2] >= 0.55]:
        x, y, right, bottom = np.rint(np.clip(row[3:7], 0, 1) * [w, h, w, h]).astype(int).tolist()
        if right > x and bottom > y:
            boxes.append((x, y, right - x, bottom - y))
    return boxes


def upscale(rgb, factor):
    """Use overlapping FSRCNN tiles to bound memory without visible seams."""
    if factor not in (2, 4):
        raise ValueError("Choose 2x or 4x upscaling.")
    h, w = rgb.shape[:2]
    output = np.empty((h * factor, w * factor, 3), dtype=np.uint8)
    tile, pad = 256, 12
    with _lock:
        sr = _model(factor)
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                top, left = max(y - pad, 0), max(x - pad, 0)
                patch = rgb[top:y + tile + pad, left:x + tile + pad]
                result = sr.upsample(cv2.cvtColor(patch, cv2.COLOR_RGB2BGR))
                target = output[y * factor:(y + tile) * factor, x * factor:(x + tile) * factor]
                i, j = (y - top) * factor, (x - left) * factor
                target[:] = result[i:i + target.shape[0], j:j + target.shape[1], ::-1]
    return output


if __name__ == "__main__":
    for filename in MODELS:
        print(_path(filename))
