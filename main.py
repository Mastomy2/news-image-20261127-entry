"""Entrypoint for the 27 November 2026 news-poster entry.

This runner is deliberately thin: all of the drawing lives in
``draw_poster``.  This module only owns the boring-but-important
plumbing around it -- finding the project directory, invoking the
renderer, placing the finished poster where the grader expects it
(``/output/entry.png``), and proving the file that landed there is
exactly the poster this entry is supposed to produce.

The poster is fully deterministic: the same renderer, the same inputs
and the same Pillow version always produce the same bytes, so the
runner checks the output against the known-good digest and size and
refuses to report success when anything drifts.
"""

import hashlib
import os
import shutil
import struct
import sys

# The poster this entry ships: a 1024x1024 PNG rendered by draw_poster.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_SIZE = 182147
EXPECTED_SHA256 = (
    "a7dc4ad6274758e6ccbe71864f10ca6b1367fe63ebd34df6cdf4a5e0ddf9e016"
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
OUTPUT_PATH = "/output/entry.png"
RENDERED_NAME = "image.png"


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
    32-bit integers.  Raises ValueError on anything malformed.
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


def _render(project_dir):
    """Run the poster renderer and return the rendered file's path.

    The renderer is imported only after switching into the project
    directory, so any relative paths it uses (fonts, assets, its own
    output file) resolve against the entry instead of the caller's
    working directory.  It writes ``image.png`` next to this script.
    """
    os.chdir(project_dir)
    import draw_poster

    draw_poster.main()
    rendered = os.path.join(project_dir, RENDERED_NAME)
    if not os.path.isfile(rendered):
        raise RuntimeError("renderer finished but %s is missing" % rendered)
    return rendered


def _verify_output(path):
    """Check the delivered PNG and return its SHA-256 digest.

    Verifies, in order: the file exists, the PNG magic bytes are
    present, the IHDR dimensions are 1024x1024, the byte size matches
    the known-good render, and the digest matches it exactly.  Any
    mismatch raises, so a bad render can never be reported as a win.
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
    """Render the poster and deliver a verified copy to /output."""
    project_dir = _project_dir()
    rendered = _render(project_dir)

    _ensure_output_dir(OUTPUT_PATH)
    shutil.copyfile(rendered, OUTPUT_PATH)

    digest = _verify_output(OUTPUT_PATH)
    print("wrote %s (%dx%d, %d bytes)" % (
        OUTPUT_PATH, EXPECTED_WIDTH, EXPECTED_HEIGHT, EXPECTED_SIZE))
    print("sha256: %s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
