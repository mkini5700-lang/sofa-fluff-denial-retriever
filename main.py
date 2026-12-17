#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge (program/v1).

Writes one picture to /output/entry.png, as the brief requires:
a 1024x1024 image, PNG or JPEG, at most 1 MiB. The finished
cartoon ships as entry.jpg beside this program (290,171 bytes at
JPEG quality 90; the lossless PNG of the same artwork is over the
1 MiB cap, and the judge sees the same decoded image either way,
with the smaller file also winning the size tie-break).

The picture won a 12-variant, three-round pairwise tournament
(see NOTES.md): an editorial-cartoon golden retriever sitting
proudly in a sea of exploded teal sofa fluff, a fluff crown on
its head and fluff on its nose, one eye smugly half-closed, the
wrecked cushion erupting on both sides, a framed sofa portrait
on the wall behind it, and a caption strip reading "I NEVER
TOUCHED THE SOFA." It beat the strongest captionless variant in
the final on comedic clarity and storytelling: the caption states
the denial the expression is already performing, which is the
whole gag of the brief.

Second full write, improving on the first parent version after
running it: the shipped bytes are pinned by SHA-256 so a swapped
or corrupted entry.jpg fails loudly instead of silently entering
a different picture, the JPEG end-of-image marker is checked as
well as the start, the atomic write fsyncs before the rename,
and the result is read back and compared byte for byte. The
temporary file's mode is set to 0644 before the rename (mkstemp
creates it 0600) so the published image is readable by the
harness from the first moment. Outside the sandbox, where
/output may not be writable, the program falls back to ./output
through the exact same code path.
"""

import hashlib
import os
import sys
import tempfile

MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_SIZE = (1024, 1024)
EXPECTED_SHA256 = (
    "621a0b5283c7e88658c7cd2f03d8e3035d5ab61db3f610a1b78c3173644e033d"
)
HERE = os.path.dirname(os.path.abspath(__file__))


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from the JPEG frame header.

    Walks the marker segments properly instead of scanning for a
    byte pattern, so marker-like bytes inside compressed data or
    a thumbnail can never be mistaken for the real frame size.
    """
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("entry.jpg does not start with the JPEG SOI marker")
    if not data.rstrip(b"\x00").endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg does not end with the JPEG EOI marker")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        if marker == 0xDA:  # start of scan: no frame header before data
            break
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2  # standalone markers carry no length field
            continue
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        if length < 2:
            raise ValueError("corrupt JPEG segment length")
        i += 2 + length
    raise ValueError("no JPEG start-of-frame marker found")


def load_entry() -> bytes:
    """Read entry.jpg beside this program and check every hard gate."""
    candidates = [
        os.path.join(HERE, "entry.jpg"),
        os.path.join(os.getcwd(), "entry.jpg"),
    ]
    data = None
    for candidate in candidates:
        if os.path.isfile(candidate):
            with open(candidate, "rb") as handle:
                data = handle.read()
            break
    if data is None:
        raise OSError("entry.jpg not found beside main.py or in the cwd")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"entry.jpg is {size[0]}x{size[1]}, expected 1024x1024")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("entry.jpg does not match the tournament winner pin")
    return data


def candidate_dirs() -> list[str]:
    """Output directories to try, best first: sandbox, then local."""
    dirs = []
    if os.path.isdir("/output"):
        dirs.append("/output")
    dirs.append(os.path.join(os.getcwd(), "output"))
    return dirs


def write_atomically(out_dir: str, data: bytes) -> str:
    """Write entry.png in out_dir atomically and return its path."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        # mkstemp creates the file 0600; widen it before the rename
        # so the published image is 0644 from the moment it appears.
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return path


def write_entry(data: bytes) -> str:
    """Write to /output/entry.png, falling back to ./output locally.

    The file is read back afterwards: success is only reported once
    the bytes on disk are exactly the shipped picture.
    """
    last_error: OSError | None = None
    for out_dir in candidate_dirs():
        try:
            path = write_atomically(out_dir, data)
        except OSError as error:  # e.g. /output present but read-only
            last_error = error
            continue
        with open(path, "rb") as handle:
            if handle.read() != data:
                raise OSError(f"read-back mismatch at {path}")
        return path
    raise OSError(f"could not write entry.png anywhere: {last_error}")


def main() -> int:
    data = load_entry()
    path = write_entry(data)
    print(f"[1024x1024 JPEG, {len(data)} bytes, sha256 pinned -> {path}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
