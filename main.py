#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Writes the entry image to /output/entry.png.

The image is an original AI-generated portrait of a tiny ginger kitten
peeking out of a soft white blanket (big green eyes, pink nose, one tiny
paw with pink toe beans showing). It ships in this repository as cat.jpg
and is copied byte-for-byte to the output path, so the program is fully
deterministic, needs no network, and runs in well under a second.

The gate accepts a whole PNG or JPEG of at most 1,048,576 bytes and at
most 1024x1024 pixels; cat.jpg is a JPEG, 1024x1024, 164,569 bytes.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = HERE / "cat.jpg"
OUTPUT = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSET, OUTPUT)
    print(f"wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
