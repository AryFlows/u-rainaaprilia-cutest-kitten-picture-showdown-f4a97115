"""Cutest Kitten Picture Showdown entry runner.

Copies the pre-rendered kitten picture shipped with this entry
(``kitten.png``, next to this file) to the grader's output directory
as ``entry.png``. Pure standard library only, so it runs in any
stock Python 3.13 sandbox.
"""

import os
import sys
import tempfile
from pathlib import Path

ASSET_NAME = "kitten.png"
OUTPUT_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_IMAGE_BYTES = 1_048_576  # grader gate: at most 1 MiB


def asset_path() -> Path:
    """Return the kitten picture path, resolved next to this file."""
    return Path(__file__).resolve().parent / ASSET_NAME


def output_dir() -> Path:
    """Return the output directory (MAKEFUN_OUTPUT_DIR or /output)."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def load_asset(source: Path) -> bytes:
    """Read the asset and check it against the grader's image gate."""
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{source} is not a PNG image")
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError(
            f"{source} is {len(data)} bytes, over the 1 MiB gate"
        )
    return data


def write_atomically(target_dir: Path, data: bytes) -> Path:
    """Write entry.png via a temp file in the same directory.

    The output directory itself is never removed or replaced (it is
    a mounted volume in the grader); only the file inside it is
    swapped in with os.replace, so a partial write can never be
    judged.
    """
    target = target_dir / OUTPUT_NAME
    fd, tmp_name = tempfile.mkstemp(
        dir=target_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return target


def main() -> int:
    source = asset_path()
    if not source.is_file():
        print(f"missing asset: {source}", file=sys.stderr)
        return 1

    try:
        data = load_asset(source)
    except (OSError, ValueError) as exc:
        print(f"invalid asset: {exc}", file=sys.stderr)
        return 1

    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    written = write_atomically(target_dir, data)
    print(f"wrote {written} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
