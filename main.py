"""Write the 3 December 2026 front page to /output/entry.png.

The entry is a finished image held in this repository (entry.png). This
program copies it, byte for byte, to the output directory. It uses only
the Python standard library, needs no network, and writes identical
bytes on every run.
"""

import hashlib
import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
SIZE_LIMIT = 1048576  # 1 MiB, the competition's cap
DIMENSION_LIMIT = 1024  # pixels on either side, the competition's cap


def image_size(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) for a PNG or JPEG, else None."""
    if data[:8] == PNG_MAGIC:
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        return width, height
    if data[:3] == JPEG_MAGIC:
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                height = int.from_bytes(data[i + 5:i + 7], "big")
                width = int.from_bytes(data[i + 7:i + 9], "big")
                return width, height
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            size = int.from_bytes(data[i + 2:i + 4], "big")
            i += 2 + size
    return None


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / SOURCE_NAME

    data = source.read_bytes()
    if data[:3] != JPEG_MAGIC and data[:8] != PNG_MAGIC:
        print(f"error: {source} is not a JPEG or PNG image", file=sys.stderr)
        return 1
    if len(data) > SIZE_LIMIT:
        print(f"error: {source} is {len(data)} bytes, over the 1 MiB limit",
              file=sys.stderr)
        return 1
    size = image_size(data)
    if size is None:
        print(f"error: {source} has no readable PNG/JPEG dimensions",
              file=sys.stderr)
        return 1
    if size[0] > DIMENSION_LIMIT or size[1] > DIMENSION_LIMIT:
        print(f"error: {source} is {size[0]}x{size[1]}, over the "
              f"{DIMENSION_LIMIT}x{DIMENSION_LIMIT} limit", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(target, "wb") as fh:
        fh.write(data)
    copied = target.read_bytes()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        print("error: copy does not match the source", file=sys.stderr)
        return 1
    print(f"wrote {target} ({len(data)} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
