"""Single-column line proposals from a grayscale page or ordered page regions."""
from PIL import Image


def _bounds(box, width, height):
    if (not isinstance(box, (list, tuple)) or len(box) != 4
            or any(type(value) is not int for value in box)):
        raise ValueError("a region must contain four integer pixel coordinates")
    left, top, right, bottom = box
    if not (0 <= left < right <= width and 0 <= top < bottom <= height):
        raise ValueError("region must be nonempty and inside the page")
    return left, top, right, bottom


def _project(image, box):
    left, top, right, bottom = box
    # Crop before thresholding so even the decision to join rows is local.
    patch = image if box == (0, 0, *image.size) else image.crop(box)
    ink = patch.point([255] * 128 + [0] * 128)
    rows = ink.getprojection()[1]
    rows.append(0)  # Close a run touching the last row.
    start = None
    for y, occupied in enumerate(rows):
        if occupied:
            if start is None:
                start = y
        elif start is not None:
            band = ink.crop((0, start, right - left, y))
            x0, _, x1, _ = band.getbbox()  # The run contains foreground.
            yield left + x0, top + start, left + x1, top + y
            start = None


def detect(image, regions=None, mode="raw"):
    """Return tight half-open (left, top, right, bottom) tuples in page pixels.

    The only mode is raw. Every empty row separates runs. Scan top to bottom
    inside each supplied region in list order. Overlaps keep their multiplicity.
    """
    if not isinstance(image, Image.Image) or image.mode != "L" or min(image.size) <= 0:
        raise ValueError("expected a nonempty Pillow L page")
    if mode != "raw":
        raise ValueError("only raw row projection is supported")
    if regions is None:
        regions = [(0, 0, *image.size)]
    if not isinstance(regions, list):
        raise ValueError("regions must be a list or None")
    boxes = [_bounds(box, *image.size) for box in regions]
    return [proposal for box in boxes for proposal in _project(image, box)]
