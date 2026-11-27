"""Publish the 25 November 2026 news image to the competition output."""

import hashlib
import os
import struct
from pathlib import Path
from tempfile import TemporaryDirectory


MAX_BYTES = 1_048_576
IMAGE_SHA256 = "0c0a9bb2dd8f3ed8bd1eb66649cd2cfab28eb113010dc4347cf78981678e09fb"


def read_entry(path: Path) -> bytes:
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png exceeds the 1 MiB limit")
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("entry.png has an invalid PNG signature")
    if len(data) < 33 or data[8:16] != b"\x00\x00\x00\x0dIHDR":
        raise ValueError("entry.png has an invalid PNG header")
    if struct.unpack_from(">II", data, 16) != (1024, 1024):
        raise ValueError("entry.png must measure 1024 by 1024 pixels")
    if hashlib.sha256(data).hexdigest() != IMAGE_SHA256:
        raise ValueError("entry.png differs from the verified original")
    return data


def main() -> None:
    data = read_entry(Path(__file__).resolve().with_name("entry.png"))
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output.mkdir(parents=True, exist_ok=True)
    # Publish a complete file even when replacing an earlier run's output.
    with TemporaryDirectory(dir=output) as staging:
        pending = Path(staging) / "entry.png"
        pending.write_bytes(data)
        pending.replace(output / "entry.png")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
