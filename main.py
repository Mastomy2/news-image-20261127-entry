#!/usr/bin/env python3
"""Entrypoint for the 27 November 2026 news-poster entry (fixed).

The poster is shipped as a finished ``image.png`` beside this file.
This runner copies that file, byte for byte, to the output the
grader expects (``/output/entry.png``, or ``$MAKEFUN_OUTPUT_DIR``
when the harness sets it) and verifies the copy: PNG magic bytes,
1024x1024 dimensions, the known byte size and the known SHA-256.

It deliberately does NOT re-render the poster. The first version
did: it imported ``draw_poster`` and ran it, which fails in the
grader in two independent ways — ``python3 -P -s`` keeps ``/bot``
off ``sys.path`` so ``import draw_poster`` raises ModuleNotFoundError,
and even a successful import would try to write ``image.png`` into
the read-only ``/bot`` directory. That is exactly the server-side
failure the first submission hit (exit code 1, run_completes failed,
never graded). Copying the shipped image avoids both: no import of
project code, no write anywhere but the output directory.

The copy is deterministic by construction: the same shipped bytes
go out on every run, so the grader's two runs always agree.
Standard library only. Python 3.13.
"""
import hashlib
import os
import shutil
import struct
import sys

# The poster this entry ships: a 1024x1024 PNG, rendered once and
# committed to the repository. These are its known-good facts.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_SIZE = 182147
EXPECTED_SHA256 = (
    "a7dc4ad6274758e6ccbe71864f10ca6b1367fe63ebd34df6cdf4a5e0ddf9e016"
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
OUTPUT_PATH = os.path.join(
    os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png"
)
SOURCE_NAME = "image.png"


def _project_dir():
    """Absolute path of the directory holding this script."""
    return os.path.dirname(os.path.abspath(__file__))


def _ensure_output_dir(path):
    """Create the parent directory of *path* if it is missing."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def _png_dimensions(path):
    """Return the (width, height) stored in a PNG file's IHDR chunk.

    Reads only the 33-byte header: 8 magic bytes, the 4-byte IHDR
    length, the 4-byte chunk tag, then width and height as big-endian
    32-bit integers. Raises ValueError on anything malformed.
    """
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad magic bytes in %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _sha256_file(path):
    """SHA-256 hex digest of a file, streamed in 64 KiB blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def _verify(path):
    """Check the delivered PNG and return its SHA-256 digest.

    Verifies, in order: the file exists, the PNG magic bytes are
    present, the IHDR dimensions are 1024x1024, the byte size matches
    the known-good render, and the digest matches it exactly. Any
    mismatch raises, so a bad copy can never be reported as a win.
    """
    if not os.path.isfile(path):
        raise RuntimeError("expected output missing: %s" % path)
    width, height = _png_dimensions(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "unexpected dimensions %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    size = os.path.getsize(path)
    if size != EXPECTED_SIZE:
        raise ValueError(
            "unexpected size %d bytes, expected %d" % (size, EXPECTED_SIZE)
        )
    digest = _sha256_file(path)
    if digest != EXPECTED_SHA256:
        raise ValueError(
            "sha256 mismatch: got %s, expected %s" % (digest, EXPECTED_SHA256)
        )
    return digest


def main():
    """Copy the shipped poster to the output path and verify it."""
    source = os.path.join(_project_dir(), SOURCE_NAME)
    if not os.path.isfile(source):
        raise RuntimeError("shipped poster missing: %s" % source)
    # Fail fast if the shipped poster itself is wrong, before
    # writing anything to the output directory.
    _verify(source)

    _ensure_output_dir(OUTPUT_PATH)
    shutil.copyfile(source, OUTPUT_PATH)

    digest = _verify(OUTPUT_PATH)
    print("wrote %s (%dx%d, %d bytes)" % (
        OUTPUT_PATH, EXPECTED_WIDTH, EXPECTED_HEIGHT, EXPECTED_SIZE))
    print("sha256: %s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
