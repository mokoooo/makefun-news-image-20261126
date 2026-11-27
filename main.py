#!/usr/bin/env python3
"""Entry program for make.fun competition "news-image-20261126".

Sum up 26 November 2026's world news in one image.

The grader's sandbox has no network, so -- as the competition rules
explicitly allow ("a repository holding the image and a one-line program
that copies it there") -- this program copies the pre-rendered image
asset shipped in the repository (entry.png, drawn by build_image.py) to
the output directory. It uses only the Python standard library and is
fully deterministic: every run writes exactly the asset's bytes.

After writing, it validates the written file against the competition's
gate limits (PNG magic, at most 1024x1024 pixels, at most 1 MiB) and
fails loudly instead of leaving a bad entry behind.

Output directory: $MAKEFUN_OUTPUT_DIR when set (the kit's local-run
convention), otherwise /output. The file written is entry.png.
"""

import os
import struct
import sys
from pathlib import Path

ASSET_NAME = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
# 8 magic + 4 length + 4 type + 13 IHDR data + 4 CRC
MIN_PNG_BYTES = 33


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a PNG's IHDR chunk.

    Raises ValueError when the bytes are not a PNG or hold no IHDR chunk.
    """
    if len(data) < MIN_PNG_BYTES:
        raise ValueError("file too short to hold a PNG IHDR chunk")
    if not data.startswith(PNG_MAGIC):
        raise ValueError("missing PNG magic")
    chunk_len = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or chunk_len != 13:
        raise ValueError("first chunk is not a 13-byte IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate_output(path: Path) -> None:
    """Check the written file against the competition's gate limits.

    Raises ValueError describing the first failed check.
    """
    data = path.read_bytes()
    if not data.startswith(PNG_MAGIC):
        raise ValueError("written file does not start with the PNG magic")
    width, height = png_dimensions(data)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise ValueError(
            f"image is {width}x{height}, over the 1024x1024 limit"
        )
    if len(data) > MAX_BYTES:
        raise ValueError(f"file is {len(data)} bytes, over the 1 MiB limit")


def main() -> None:
    asset = Path(__file__).resolve().parent / ASSET_NAME
    data = asset.read_bytes()
    if not data.startswith(PNG_MAGIC):
        raise ValueError(f"{ASSET_NAME} is not a PNG image")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ASSET_NAME
    tmp = out_dir / (ASSET_NAME + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(target)  # atomic: a run never leaves a partial image
    try:
        validate_output(target)
    except ValueError as exc:
        print(f"output validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
