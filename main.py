#!/usr/bin/env python3
"""Emit the 3 December 2026 front page as /output/entry.png.

The finished front page ships in this repository as entry.png. This
script (Python 3.13, standard library only) places an exact copy of it
in the output directory. It needs no network, reads nothing but the
bundled image, and produces the same bytes on every run.

Before copying, it checks the image is a well-formed PNG or JPEG
inside the competition's limits (at most 1024x1024 pixels, at most
1 MiB), and for a PNG it walks every chunk, checks each chunk's CRC
and requires the IEND terminator with nothing after it. After copying
it re-reads the output and compares hashes, so a bad write is caught.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

IMAGE_FILE = "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(blob):
    """Width and height from a PNG header, or None."""
    return (int.from_bytes(blob[16:20], "big"),
            int.from_bytes(blob[20:24], "big"))


def jpeg_dimensions(blob):
    """Width and height from a JPEG's first SOF marker, or None."""
    pos = 2
    while pos + 9 < len(blob):
        if blob[pos] != 0xFF:
            pos += 1
            continue
        marker = blob[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(blob[pos + 5:pos + 7], "big")
            width = int.from_bytes(blob[pos + 7:pos + 9], "big")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = int.from_bytes(blob[pos + 2:pos + 4], "big")
        pos += 2 + size
    return None


def png_is_sound(blob):
    """Check a PNG's chunks: CRCs, IEND present, nothing after it."""
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a PNG"
    offset = 8
    while offset + 8 <= len(blob):
        size = struct.unpack(">I", blob[offset:offset + 4])[0]
        kind = blob[offset + 4:offset + 8]
        chunk_end = offset + 12 + size
        if chunk_end > len(blob):
            return f"chunk {kind!r} runs past the end of the file"
        want = struct.unpack(">I", blob[chunk_end - 4:chunk_end])[0]
        got = zlib.crc32(kind + blob[offset + 8:offset + 8 + size]) & 0xFFFFFFFF
        if want != got:
            return f"chunk {kind!r} fails its CRC"
        if kind == b"IEND":
            if chunk_end != len(blob):
                return "bytes follow the IEND chunk"
            return None
        offset = chunk_end
    return "missing IEND chunk"


def run():
    root = Path(__file__).resolve().parent
    source_path = root / IMAGE_FILE
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest_path = dest_dir / IMAGE_FILE

    blob = source_path.read_bytes()
    is_jpeg = blob[:3] == b"\xff\xd8\xff"
    is_png = blob[:8] == b"\x89PNG\r\n\x1a\n"
    if not (is_jpeg or is_png):
        print(f"error: {source_path} is neither PNG nor JPEG", file=sys.stderr)
        return 1
    if len(blob) > MAX_BYTES:
        print(f"error: {source_path} is {len(blob)} bytes, over the "
              f"{MAX_BYTES} limit", file=sys.stderr)
        return 1
    if is_png:
        problem = png_is_sound(blob)
        if problem is not None:
            print(f"error: {source_path} PNG is unsound: {problem}",
                  file=sys.stderr)
            return 1
    dims = png_dimensions(blob) if is_png else jpeg_dimensions(blob)
    if dims is None:
        print(f"error: {source_path} has no readable dimensions",
              file=sys.stderr)
        return 1
    if dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        print(f"error: {source_path} is {dims[0]}x{dims[1]}, over the "
              f"{MAX_SIDE}x{MAX_SIDE} limit", file=sys.stderr)
        return 1

    dest_dir.mkdir(parents=True, exist_ok=True)
    with open(dest_path, "wb") as handle:
        handle.write(blob)
    if hashlib.sha256(dest_path.read_bytes()).hexdigest() != \
            hashlib.sha256(blob).hexdigest():
        print("error: the copy does not match the source", file=sys.stderr)
        return 1
    print(f"wrote {dest_path} ({len(blob)} bytes, {dims[0]}x{dims[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
