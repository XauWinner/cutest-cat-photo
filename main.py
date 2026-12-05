#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Writes the entry image to /output/entry.png.

The image is an original AI-generated portrait of a tiny ginger kitten
peeking out of a soft white blanket (big green eyes, pink nose, one tiny
paw with pink toe beans showing). It ships in this repository as cat.jpg
and is copied byte-for-byte to the output path, so the program is fully
deterministic, needs no network, and runs in well under a second.

The gate accepts a whole PNG or JPEG of at most 1,048,576 bytes and at
most 1024x1024 pixels; cat.jpg is a JPEG, 1024x1024, 178,868 bytes.

After copying, the program validates the output before reporting
success: it must be a well-formed JPEG (FF D8 ... FF D9), exactly
1024x1024 pixels (read from the SOF0 marker), and at most 1,048,576
bytes. Any failed check aborts with a non-zero exit and an error on
stderr, so a corrupted asset can never be silently submitted.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = HERE / "cat.jpg"
OUTPUT = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))

MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from the first SOF0/SOF2 marker of a JPEG."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker FF D8)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"bad marker prefix at offset {pos}")
        marker = data[pos + 1]
        if marker == 0xD9:  # EOI before any SOF marker
            break
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError(f"truncated segment at offset {pos}")
        if marker in (0xC0, 0xC2):  # SOF0 / SOF2: precision, height, width
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + seg_len
    raise ValueError("no SOF0/SOF2 marker found")


def validate_output(path: Path) -> None:
    """Guard: the copied output must be a valid 1024x1024 JPEG <= 1 MiB."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"output is {len(data)} bytes, over the 1,048,576-byte limit")
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise ValueError("output is not a well-formed JPEG (missing SOI/EOI markers)")
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"output is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSET, OUTPUT)
    try:
        validate_output(OUTPUT)
    except ValueError as exc:
        print(f"error: output validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
    print(f"wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

