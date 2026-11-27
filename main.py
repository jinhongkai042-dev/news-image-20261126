"""Write the approved 26 November 2026 news image for make.fun."""

from hashlib import sha256
import os
from pathlib import Path
from tempfile import TemporaryDirectory


IMAGE_SHA256 = "2c3190086dce49c6b4058578cd624b1ccefbf9b62ec80ccdd25c011a15d2eb02"


def verify_image(data: bytes, path: Path) -> None:
    digest = sha256(data).hexdigest()
    if digest != IMAGE_SHA256:
        raise ValueError(
            f"SHA-256 mismatch for {path}: expected {IMAGE_SHA256}, got {digest}"
        )


def main() -> None:
    source = Path(__file__).resolve().with_name("entry.png")
    image = source.read_bytes()
    verify_image(image, source)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"

    # Publish the copy only after its bytes have been read back and checked.
    with TemporaryDirectory(dir=output_dir) as staging_dir:
        copied_image = Path(staging_dir) / destination.name
        copied_image.write_bytes(image)
        verify_image(copied_image.read_bytes(), copied_image)
        copied_image.replace(destination)


if __name__ == "__main__":
    main()
