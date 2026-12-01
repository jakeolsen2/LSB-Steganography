import hashlib
import io
import os
import sys

import numpy as np

from PIL import Image

import PLShandler as plsh


_CCW = {"tl": "tr", "tr": "br", "bl": "tl", "br": "bl"}
_CW = {"tl": "bl", "tr": "tl", "bl": "br", "br": "tr"}

def _boxes(width, height):
    w, h = width // 2, height // 2
    return {
        "tl": (0, 0, w, h),
        "tr": (w, 0, 2 * w, h),
        "bl": (0, h, w, 2 * h),
        "br": (w, h, 2 * w, 2 * h),
    }


def _move_point(x, y, order, width, height):
    boxes = _boxes(width, height)
    for dest, src in order.items():
        sx0, sy0, sx1, sy1 = boxes[src]
        if sx0 <= x < sx1 and sy0 <= y < sy1:
            dx0, dy0 = boxes[dest][:2]
            return x - sx0 + dx0, y - sy0 + dy0
    return x, y

def _swap(img, order):
    out = img.copy()
    w, h = img.width // 2, img.height // 2
    boxes = {
        "tl": (0, 0, w, h),
        "tr": (w, 0, 2 * w, h),
        "bl": (0, h, w, 2 * h),
        "br": (w, h, 2 * w, 2 * h),
    }
    for dest, src in order.items():
        out.paste(img.crop(boxes[src]), boxes[dest][:2])
    return out


def quadrant_ccw(img):
    """Move each quadrant one spot counterclockwise (TL -> BL -> BR -> TR -> TL)."""
    return _swap(img, _CCW)


def quadrant_cw(img):
    """Move each quadrant one spot clockwise. Also undoes quadrant_ccw."""
    return _swap(img, _CW)


MANIPULATIONS = {
    "Quadrant swap (counterclockwise)": quadrant_ccw,
}

_ORDERS = {
    "Quadrant swap (counterclockwise)": _CCW,
}

UNDO = {
    "Quadrant swap (counterclockwise)": quadrant_cw,
}


def apply_in_place(name, path):
    """Run a manipulation on an already-encoded image and overwrite it."""
    img = Image.open(path)
    MANIPULATIONS[name](img).save(path)


def undo_to_buffer(name, path):
    """
    Reverse a manipulation and return the result as an in-memory PNG, so
    LsbDecoding reads the pixels back in their original spots. The file in
    output/ isn't changed.
    """
    buf = io.BytesIO()
    UNDO[name](Image.open(path)).save(buf, format="PNG")
    buf.seek(0)
    return buf

def apply_after_encoding(name, stego_path, pls_enc_path, pls_password):
    img = Image.open(stego_path)
    width, height = img.size
    MANIPULATIONS[name](img).save(stego_path)

    key = hashlib.sha256(pls_password.encode()).digest()
    pls_path = pls_enc_path[:-len(".enc")]
    plsh.decrypt_file(key, pls_enc_path, pls_path)
    pls = np.genfromtxt(pls_path, delimiter="\t").astype(int).reshape(-1)

    # LSB.py numbers pixels as x * height + y
    order = _ORDERS[name]
    new_pls = []
    for p in pls:
        x, y = _move_point(p // height, p % height, order, width, height)
        new_pls.append(x * height + y)

    np.savetxt(pls_path, np.array(new_pls), delimiter="\t")
    plsh.encrypt_file(key, pls_path, pls_enc_path)
    os.remove(pls_path)

def apply(name, in_path, out_path):
    """Load an image, run the named manipulation, save the result."""
    img = Image.open(in_path)
    result = MANIPULATIONS[name](img)
    result.save(out_path)  # use .png, JPEG compression would mess up the LSBs later
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python Manipulate.py <input image> <output image.png>")
        sys.exit(1)
    apply("Quadrant swap (counterclockwise)", sys.argv[1], sys.argv[2])
    print(f"Saved {sys.argv[2]}")