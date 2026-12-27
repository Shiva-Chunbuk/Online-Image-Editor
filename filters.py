"""Photo effects for RGB uint8 arrays."""

import cv2
import numpy as np


LOOKS = {
    "cinema": dict(contrast=18, saturation=-22, warmth=-22, vignette=44),
    "vivid": dict(contrast=13, saturation=42, sharpness=28),
    "fade": dict(contrast=-29, saturation=-22, brightness=9),
    "golden": dict(warmth=72, brightness=9, saturation=17),
}


def adjust(rgb, brightness=0, contrast=0, saturation=0, warmth=0,
           sharpness=0, vignette=0, blur=0):
    out = rgb
    if brightness or contrast:
        gain = 1 + contrast / 100
        out = cv2.addWeighted(out, gain, out, 0, brightness + 128 * (1 - gain))
    if saturation or warmth:
        amount = saturation / 100
        matrix = (1 + amount) * np.eye(3) - amount * np.array([.299, .587, .114])
        out = cv2.transform(out, np.column_stack((matrix, [.45 * warmth, .1 * warmth, -.45 * warmth])))
    scale = max(.7, min(rgb.shape[:2]) / 1000)
    if sharpness:
        detail = cv2.GaussianBlur(out, (0, 0), scale)
        out = cv2.addWeighted(out, 1 + sharpness / 60, detail, -sharpness / 60, 0)
    if blur:
        out = cv2.GaussianBlur(out, (0, 0), min(18, scale * blur / 10))
    if vignette:
        h, w = out.shape[:2]
        x = cv2.getGaussianKernel(w, w * .4, cv2.CV_32F)
        y = cv2.getGaussianKernel(h, h * .4, cv2.CV_32F)
        mask = y @ x.T
        mask /= mask.max()
        mask = 1 - (1 - mask) * (vignette / 100)
        out = np.multiply(out, mask[:, :, None], out=np.empty_like(out), casting="unsafe")
    return out


def preset(rgb, name, intensity=100):
    if name == "original" or intensity == 0:
        return rgb
    if name in LOOKS:
        out = adjust(rgb, **LOOKS[name])
    elif name == "sepia":
        out = cv2.transform(rgb, np.array([[.393, .769, .189],
                                          [.349, .686, .168],
                                          [.272, .534, .131]]))
    elif name in ("mono", "sketch"):
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if name == "sketch":
            base = cv2.GaussianBlur(gray, (0, 0), max(1, min(gray.shape) / 180))
            gray = cv2.divide(gray, np.maximum(base, 1), scale=255)
        out = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
    else:
        raise ValueError("Unknown preset.")
    return cv2.addWeighted(rgb, 1 - intensity / 100, out, intensity / 100, 0)


def auto_enhance(rgb):
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    light = lab[:, :, 0]
    enhanced = cv2.createCLAHE(clipLimit=2, tileGridSize=(8, 8)).apply(light)
    lab[:, :, 0] = cv2.addWeighted(light, .35, enhanced, .65, 0)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def blur_faces(rgb, boxes, strength=65):
    if not strength:
        return rgb
    out = rgb.copy()
    h, w = out.shape[:2]
    for x, y, bw, bh in boxes:
        x0, y0, x1, y1 = max(0, x), max(0, y), min(w, x + bw), min(h, y + bh)
        if x0 >= x1 or y0 >= y1:
            continue
        face = out[y0:y1, x0:x1]
        size = 2 * max(1, round(min(face.shape[:2]) * strength / 480)) + 1
        for _ in range(3):
            cv2.blur(face, (size, size), dst=face)
    return out


def inpaint(rgb, mask):
    if mask.shape != rgb.shape[:2]:
        raise ValueError("The brush mask must match the photo size.")
    if not mask.any():
        return rgb
    if mask.all():
        raise ValueError("Leave some background unmarked to fill the selection.")
    return cv2.inpaint(rgb, mask.astype(np.uint8, copy=False), 3, cv2.INPAINT_TELEA)
