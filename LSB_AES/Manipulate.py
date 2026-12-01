import random
import sys

from PIL import Image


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


def _swap(img, order):
    out = img.copy()
    boxes = _boxes(img.width, img.height)
    for dest, src in order.items():
        out.paste(img.crop(boxes[src]), boxes[dest][:2])
    return out


def quadrant_ccw(img):
    return _swap(img, _CCW)


def quadrant_cw(img):
    return _swap(img, _CW)

def random_hue(img):
    shift = random.randint(1, 255)
    h, s, v = img.convert("RGB").convert("HSV").split()
    h = h.point(lambda x: (x + shift) % 256)
    print(f"  hue shifted by {shift * 360 // 256} degrees")
    return Image.merge("HSV", (h, s, v)).convert("RGB")

def random_pixel_deletion(img, percent=5):
    out = img.convert("RGB")
    pixels = out.load()
    total = out.width * out.height
    count = total * percent // 100
    for p in random.sample(range(total), count):
        pixels[p % out.width, p // out.width] = (0, 0, 0)
    print(f"  deleted {count} of {total} pixels ({percent}%)")
    return out

MANIPULATIONS = {
    "Quadrant swap (counterclockwise)": quadrant_ccw,
    "Random hue shift": random_hue,
    "Random pixel deletion": random_pixel_deletion,
}


def apply_in_place(name, path):
    img = Image.open(path)
    MANIPULATIONS[name](img).save(path)


def apply(name, in_path, out_path):
    img = Image.open(in_path)
    result = MANIPULATIONS[name](img)
    result.save(out_path)
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python Manipulate.py <input image> <output image.png>")
        sys.exit(1)
    apply("Quadrant swap (counterclockwise)", sys.argv[1], sys.argv[2])
    print(f"Saved {sys.argv[2]}")