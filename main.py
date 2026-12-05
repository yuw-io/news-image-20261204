#!/usr/bin/env python3
"""Deliver the 4 December 2026 world-news poster as ``entry.png``.

The poster itself ships in this repository as ``image.png`` (1024x1024,
33 stories from 11 regions: 14 pictured cards and 19 one-line briefs).
This program copies it, unchanged, into the grading output directory:
``$MAKEFUN_OUTPUT_DIR`` when that variable is set, ``/output`` when it
is not.  The repository is mounted read-only in the grading sandbox,
so the copy is never written next to this script there.  Run it with:

    python3 main.py

Standard library only.
"""

from __future__ import annotations

import os
import shutil
import struct
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

POSTER_NAME = "image.png"   # the finished poster, shipped in the repo
ENTRY_NAME = "entry.png"    # the name the entry is delivered under

# The poster has one fixed size; a file of any other size is not the
# verified poster and must not be delivered.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
POSTER_WIDTH = 1024
POSTER_HEIGHT = 1024


def check_poster(path: Path) -> None:
    """Raise ``ValueError`` unless ``path`` is a 1024x1024 PNG.

    Only the first 24 bytes are read: the PNG signature plus the
    width and height stored in the IHDR chunk.
    """
    with path.open("rb") as handle:
        head = handle.read(24)

    if len(head) < 24 or not head.startswith(PNG_MAGIC):
        raise ValueError(f"{path}: bad PNG signature")

    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (POSTER_WIDTH, POSTER_HEIGHT):
        raise ValueError(
            f"{path}: expected {POSTER_WIDTH}x{POSTER_HEIGHT}, "
            f"found {width}x{height}"
        )


def deliver_poster() -> Path:
    """Copy the poster to ``entry.png`` and return the written path.

    The first-choice destination is the grading output directory
    (``$MAKEFUN_OUTPUT_DIR``, default ``/output``).  If writing there
    fails -- for instance on a developer machine with no such
    directory -- the script's own directory is tried instead and a
    note is printed saying so.

    Raises:
        FileNotFoundError: the poster is missing beside the script.
        OSError: the poster could not be written to either place.
    """
    poster = SCRIPT_DIR / POSTER_NAME
    if not poster.is_file():
        raise FileNotFoundError(f"poster missing: {poster}")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    failure: OSError | None = None

    for target_dir in (out_dir, SCRIPT_DIR):
        target = target_dir / ENTRY_NAME
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            # A plain copy, never a re-encode: the delivered entry has
            # to be the verified poster byte for byte.
            shutil.copyfile(poster, target)
        except OSError as exc:
            failure = exc
            continue
        if target_dir != out_dir:
            print(
                f"note: {out_dir} is not writable; "
                f"wrote to {target_dir} instead",
                file=sys.stderr,
            )
        return target

    raise OSError(f"could not write {ENTRY_NAME} anywhere: {failure}")


def main() -> int:
    """Copy the poster out, verify the copy, and report what happened."""
    try:
        written = deliver_poster()
        check_poster(written)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    size = written.stat().st_size
    print(
        f"delivered entry.png to {written} "
        f"({size} bytes, verified {POSTER_WIDTH}x{POSTER_HEIGHT} PNG)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
