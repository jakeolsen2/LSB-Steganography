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


def _even_size(img):
    """Trim the last row/column if needed so the image splits into equal quadrants."""
    width, height = img.size
    return img.crop((0, 0, width - width % 2, height - height % 2))


def _quadrants(img):
    """Return (top_left, top_right, bottom_left, bottom_right) of an even-sized image."""
    width, height = img.size
    w, h = width // 2, height // 2
    return (
        img.crop((0, 0, w, h)),
        img.crop((w, 0, width, h)),
        img.crop((0, h, w, height)),
        img.crop((w, h, width, height)),
    )


def _assemble(tl, tr, bl, br):
    """Paste 4 equal-sized quadrants into one image."""
    w, h = tl.size
    out = Image.new(tl.mode, (w * 2, h * 2))
    out.paste(tl, (0, 0))
    out.paste(tr, (w, 0))
    out.paste(bl, (0, h))
    out.paste(br, (w, h))
    return out


def quadrant_ccw(img):
    """
    Move each quadrant one spot counterclockwise:
        top-left -> bottom-left -> bottom-right -> top-right -> top-left
    """
    tl, tr, bl, br = _quadrants(_even_size(img))
    # new top-left gets old top-right, new top-right gets old bottom-right, etc.
    return _assemble(tl=tr, tr=br, bl=tl, br=bl)


def quadrant_ccw_undo(img):
    """Reverse quadrant_ccw (move each quadrant one spot clockwise)."""
    tl, tr, bl, br = _quadrants(_even_size(img))
    return _assemble(tl=bl, tr=tl, bl=br, br=tr)


# name shown in the menu/dropdown -> function
MANIPULATIONS = {
    "Quadrant swap (counterclockwise)": quadrant_ccw,
}

def to_buffer(name, in_path):
    """Run a manipulation and return the result as an in-memory PNG."""
    buf = io.BytesIO()
    MANIPULATIONS[name](Image.open(in_path).convert("RGB")).save(buf, format="PNG")
    buf.seek(0)
    return buf


def apply(name, in_path, out_path):
    """Load an image, run the named manipulation, save the result."""
    img = Image.open(in_path).convert("RGB")
    result = MANIPULATIONS[name](img)
    result.save(out_path)  # use .png, JPEG compression would mess up the LSBs later
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python Manipulate.py <input image> <output image.png>")
        sys.exit(1)
    apply("Quadrant swap (counterclockwise)", sys.argv[1], sys.argv[2])
    print(f"Saved {sys.argv[2]}")
