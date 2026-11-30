"""
Manipulate.py - automated image manipulations for preparing cover images.

Right now there's one manipulation: split the image into 4 quadrants and
move each one counterclockwise into a new image (what we were doing by hand
in Photopea). Each manipulation is a function that takes a PIL image and
returns a new one, and gets registered in MANIPULATIONS so a dropdown/menu
can list them later.

Usage:
    python Manipulate.py <input image> <output image.png>
"""
import io
import sys

from PIL import Image


# where each quadrant's pixels come from: destination <- source
_CCW = {"tl": "tr", "tr": "br", "bl": "tl", "br": "bl"}
_CW = {"tl": "bl", "tr": "tl", "bl": "br", "br": "tr"}


def _swap(img, order):
    """
    Move the 4 quadrants around according to order. The image keeps its exact
    size: if a side is odd, the leftover last row/column just stays where it
    is. That matters because the message is already hidden in the pixels, so
    nothing can be trimmed or the pixel locations stop lining up.
    """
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


# name shown in the menu/dropdown -> function
MANIPULATIONS = {
    "Quadrant swap (counterclockwise)": quadrant_ccw,
}

# how to reverse each manipulation before decoding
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