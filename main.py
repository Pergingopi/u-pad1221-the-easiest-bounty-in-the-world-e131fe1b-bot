#!/usr/bin/env python3
"""The Easiest Bounty in the World — one-word entry.

The whole contest is choosing one word well. This program publishes
the chosen word, "sonder", to /output/entry.txt and nothing else.

Sonder (n.): the realization that each random passerby is living a
life as vivid and complex as your own — beautiful, strange, powerful,
fresh, and complete on its own, with no explanation needed.
"""

from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    """A single-word entry plus the gate it must pass."""

    word: str
    min_chars: int = 1
    max_chars: int = 280

    def checked(self) -> str:
        """Return the word, raising unless it is exactly one word in gate."""
        text = self.word
        if not (self.min_chars <= len(text) <= self.max_chars):
            raise ValueError(
                f"entry must be {self.min_chars}-{self.max_chars} characters"
            )
        if any(ch.isspace() for ch in text):
            raise ValueError("entry must be exactly one word")
        return text


def output_dir(argv: list[str]) -> str:
    """First argument wins, then OUTPUT_DIR, then the harness default."""
    if len(argv) > 1:
        return argv[1]
    return os.environ.get("OUTPUT_DIR", "/output")


def publish(entry: Entry, outdir: str) -> str:
    """Atomically write the word to <outdir>/entry.txt (mode 0644).

    The file is staged in a temporary file inside the output directory
    and moved into place, so the mount point itself is never removed.
    """
    word = entry.checked()
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.txt")
    handle, staging = tempfile.mkstemp(dir=outdir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(word)
        os.chmod(staging, 0o644)
        os.replace(staging, target)
    except BaseException:
        try:
            os.unlink(staging)
        except OSError:
            pass
        raise
    return target


def run(argv: list[str]) -> int:
    entry = Entry(word="sonder")
    target = publish(entry, output_dir(argv))
    print(f"wrote {len(entry.word)} chars to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
