"""Write uncropped 600, 660 and 800 px copies of a science-figure PNG."""

import argparse
from pathlib import Path

from PIL import Image


WIDTHS = (600, 660, 800)
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path, help="source PNG, at least 800 pixels wide")
    parser.add_argument("--out", type=Path, required=True,
                        help="directory for the three review PNGs; the source is not changed")
    args = parser.parse_args()
    with Image.open(args.png) as image:
        if image.format != "PNG" or image.width < max(WIDTHS):
            parser.error("export a PNG at least 800 px wide; do not upscale small screenshots for review")
        args.out.mkdir(parents=True, exist_ok=True)
        for w in WIDTHS:
            h = max(1, round(image.height * w / image.width))
            path = args.out / f"{args.png.stem}-{w}px.png"
            if path.resolve() == args.png.resolve():
                parser.error("the review output cannot overwrite the source")
            # Keep the full canvas, all four edges, and the physical aspect.
            preview = image.resize((w, h), resample=LANCZOS)
            preview.save(path)
            print(f"{path}  {w} × {h} px")


if __name__ == "__main__":
    main()
