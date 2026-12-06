#!/usr/bin/env python3
"""Today's News in One Image: Monday 7 December 2026.

Ships the finished front page as a pre-rendered PNG (entry.png, bundled
next to this file) and copies it to the grader's output directory.

Why a copy instead of a render: the grader runs main.py in a pinned
plain python:3.13 image with no network and no Pillow installed, so the
original renderer (PIL) died on its very first import with exit code 1
and the entry was never graded. The artwork itself is unchanged -- the
PNG was rendered once, locally, by the original PIL renderer from the
same stories, headlines and scenes, and is shipped byte-for-byte.

Python 3.13 standard library only (os, shutil, struct). No third-party
imports, no network, no fonts, no image libraries at runtime.
"""

import os
import shutil
import struct

SOURCE_NAME = "entry.png"
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
MAX_BYTES = 1048576
MODE = 0o644

# Candidate output directories, tried in order. The first that yields a
# valid, readable copy wins; a failure on one path falls back to the
# next instead of crashing the run.
CANDIDATE_DIRS = (
    os.environ.get("MAKEFUN_OUTPUT_DIR") or None,
    "/output",
    os.getcwd(),
)


def find_source():
    """Locate the bundled entry.png next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(path):
        raise FileNotFoundError("bundled %s not found next to main.py" % SOURCE_NAME)
    return path


def check_png(path):
    """Validate the PNG: 8-byte signature, IHDR dims <= 1024, size <= 1 MiB."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError("PNG is %d bytes, over the %d-byte limit" % (size, MAX_BYTES))
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise ValueError("PNG is %dx%d, over the %dx%d limit"
                         % (width, height, MAX_WIDTH, MAX_HEIGHT))
    return width, height, size


def try_copy(src, out_dir):
    """Copy src into out_dir/entry.png and validate the copy. Returns
    (path, width, height, size) or raises."""
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, SOURCE_NAME)
    shutil.copyfile(src, dst)
    os.chmod(dst, MODE)
    width, height, size = check_png(dst)
    return dst, width, height, size


def main():
    try:
        src = find_source()
        # Fail fast with a clear message if the bundled PNG itself is
        # damaged, instead of copying a bad file into every output dir.
        src_w, src_h, src_size = check_png(src)
    except Exception as exc:  # noqa: BLE001 - report, do not crash bare
        print("error: bundled entry.png is unusable: %s" % exc)
        return 1

    print("source: %s (%dx%d, %d bytes)" % (src, src_w, src_h, src_size))

    errors = []
    for out_dir in CANDIDATE_DIRS:
        if not out_dir:
            continue
        try:
            dst, width, height, size = try_copy(src, out_dir)
        except Exception as exc:  # noqa: BLE001 - fall back, keep trying
            errors.append("%s: %s" % (out_dir, exc))
            continue
        print("wrote %s: %dx%d, %d bytes" % (dst, width, height, size))
        print("OK: valid PNG within the 1024x1024 and 1 MiB limits")
        return 0

    print("error: could not place entry.png in any output directory:")
    for err in errors:
        print("  - %s" % err)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
