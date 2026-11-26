#!/usr/bin/env python3
"""Crop and resize any photo to a site frame, ready to drop into public/assets/images/.

Usage:
  .venv/bin/python tools/prepare_image.py <source> <frame> <output> [--focus X]

  source   any PNG / JPG / WebP, e.g. ~/Downloads/new-photo.png
  frame    one of the frames below
  output   path under public/assets/images/, e.g. products/harvest-sack.jpg
           (lowercase, hyphens, no spaces; replacing a file keeps every page linked to it)
  --focus  0–1, where the subject sits left→right (default 0.5 = centre).
           Use it so the crop keeps the subject, e.g. --focus 0.55.
  --pad    fit the whole photo and fill the spare space with the photo's own
           background colour instead of cropping. Use it for product shots on a
           plain background, so no part of the bag is cut off.

Frames (shape and size each slot on the site expects):
  hero      3:2   1600 × 1067   page heroes (About, Products, product pages), spec photos
  product   9:7   1152 × 896    Products page format cards
  card      7:4   1344 × 768    Home "Six Flagship Core Products" cards
  wide      16:7  1536 × 672    wide About photos (mill floor, loom hall)
  square    1:1   1024 × 1024   Home hero photo
  catalog   4:5   640 × 800     Products page catalogue (use --pad for studio shots)

Output: progressive JPEG, quality 78, colour profile kept, other metadata removed.
Needs Pillow (in requirements-dev.txt).
"""
import argparse
import pathlib
import sys

from PIL import Image, ImageOps

FRAMES = {
    "hero": (1600, 1067),
    "product": (1152, 896),
    "card": (1344, 768),
    "wide": (1536, 672),
    "square": (1024, 1024),
    "catalog": (640, 800),
    "process": (1200, 900),
    "thumb": (640, 640),
}
IMAGES = pathlib.Path(__file__).resolve().parent.parent / "public" / "assets" / "images"


def fit(img, width, height, focus=0.5, pad=False):
    """Return img at exactly width × height: cropped around `focus`, or padded (pad=True)."""
    target = width / height
    if pad:
        # Spare space takes the colour of the photo's top corners (its backdrop).
        corners = [img.getpixel((2, 2)), img.getpixel((img.width - 3, 2))]
        fill = tuple(sum(c[i] for c in corners) // 2 for i in range(3))
        if img.width / img.height > target:      # too wide: add space on top (the base stays grounded)
            canvas = Image.new("RGB", (img.width, round(img.width / target)), fill)
            canvas.paste(img, (0, canvas.height - img.height))
        else:                                    # too tall: add space at the sides
            canvas = Image.new("RGB", (round(img.height * target), img.height), fill)
            canvas.paste(img, ((canvas.width - img.width) // 2, 0))
        return canvas.resize((width, height), Image.LANCZOS)
    # Crop to the frame's shape around the focus point, then resize.
    if img.width / img.height > target:          # too wide: trim the sides
        crop_w = round(img.height * target)
        left = min(max(round(img.width * focus - crop_w / 2), 0), img.width - crop_w)
        box = (left, 0, left + crop_w, img.height)
    else:                                        # too tall: trim top and bottom, centred
        crop_h = round(img.width / target)
        top = (img.height - crop_h) // 2
        box = (0, top, img.width, top + crop_h)
    return img.crop(box).resize((width, height), Image.LANCZOS)


def save(img, out, icc=None):
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "JPEG", quality=78, optimize=True, progressive=True, icc_profile=icc)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("frame", choices=FRAMES)
    ap.add_argument("output", help="path under public/assets/images/, e.g. products/new-bag.jpg")
    ap.add_argument("--focus", type=float, default=0.5)
    ap.add_argument("--pad", action="store_true")
    args = ap.parse_args()

    out = IMAGES / args.output
    if out.suffix != ".jpg" or out.name != out.name.lower() or " " in args.output:
        sys.exit("output must be a lowercase .jpg name without spaces, e.g. products/new-bag.jpg")
    width, height = FRAMES[args.frame]

    img = Image.open(pathlib.Path(args.source).expanduser())
    img = ImageOps.exif_transpose(img)
    icc = img.info.get("icc_profile")
    img = img.convert("RGB")
    if not args.pad and (img.width < width or img.height < height):
        print(f"warning: source is {img.width}×{img.height}, smaller than the {width}×{height} frame; "
              "it will look soft. Use a larger original if you have one.")

    save(fit(img, width, height, args.focus, args.pad), out, icc)
    rel = out.relative_to(IMAGES.parent.parent.parent)
    print(f"saved {rel}  {width}×{height}, {out.stat().st_size // 1024} KB")
    print(f'in HTML: src="assets/images/{args.output}" width="{width}" height="{height}"  (then run python3 build.py)')


if __name__ == "__main__":
    main()
