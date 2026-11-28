#!/usr/bin/env python3
"""Runner for the make.fun news-image-20261127 entry (v4).

Reads the poster ``image.png`` next to this file, checks it is a
real PNG of exactly 1024x1024 pixels and at most 1 MiB, and copies
it byte-for-byte to ``entry.png`` in the output directory
(``$MAKEFUN_OUTPUT_DIR``, or ``/output`` when unset). The poster
is drawn by ``draw_poster.py``; this runner never edits it, so the
graded bytes are exactly the bytes the drawing program produced.
The v4 poster carries search-verified sources (see SOURCES.md);
this runner never edits those either.

The copy is deterministic: running this twice writes identical
bytes, which the grader requires (it runs the program twice and
compares). Verified locally 28 Nov 2026 (v4 poster, 169,338 bytes):
two runs, same SHA-256.

Standard library only. Python 3.13.
"""
import hashlib
import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024
WANT_W, WANT_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(1)


def check(data):
    if len(data) < 33:
        die("image.png is too small to be a PNG (%d bytes)" % len(data))
    if data[:8] != PNG_MAGIC:
        die("image.png is not a PNG file (bad signature)")
    if data[12:16] != b"IHDR":
        die("image.png has no IHDR chunk")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (WANT_W, WANT_H):
        die("image.png is %dx%d, expected 1024x1024" % (w, h))


def main():
    here = Path(__file__).resolve().parent
    src = here / "image.png"
    if not src.is_file():
        die("image.png not found next to main.py")
    try:
        data = src.read_bytes()
    except OSError as exc:
        die("cannot read image.png: %s" % exc)
    if not data:
        die("image.png is empty")
    if len(data) > MAX_BYTES:
        die("image.png is %d bytes, over the 1 MiB limit" % len(data))
    check(data)
    digest = hashlib.sha256(data).hexdigest()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "entry.png"
        out_path.write_bytes(data)
    except OSError as exc:
        die("cannot write entry.png: %s" % exc)
    if hashlib.sha256(out_path.read_bytes()).hexdigest() != digest:
        die("entry.png differs from image.png after copy")
    print("wrote %s (%d bytes, sha256 %s)" % (out_path, len(data), digest))


if __name__ == "__main__":
    main()
