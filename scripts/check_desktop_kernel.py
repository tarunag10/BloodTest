#!/usr/bin/env python3
"""Verify each desktop domain kernel still mirrors its CLI source module.

The desktop app keeps a copy of the pure domain module with the namespace
swapped and may add desktop-only helpers (sample payloads, summary formatters).
This check extracts every top-level item from the CLI module's shared section
(everything before the first benchmark function) and requires the desktop copy
to still contain the same item, so the two copies cannot drift silently.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "desktop"
SKIP = {"main.blood", "package.blood", "desktop_tests.blood"}
ITEM_START = re.compile(r"^(?:@derive\b|pub fn |priv fn |fn |pub struct |pub enum |pub const |pub type )")


def normalise(text: str) -> str:
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        lines.append(line.rstrip())
    return re.sub(r"^namespace\s+\w+", "namespace NS", "\n".join(lines), count=1, flags=re.M)


def items(text: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        if ITEM_START.match(line) and current:
            blocks.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append("\n".join(current))
    return [normalise(b) for b in blocks if b.strip()]


def main() -> int:
    failures = []
    for df in sorted(DESKTOP.glob("*.blood")):
        if df.name in SKIP:
            continue
        source_name = "workflow.blood" if df.name == "kernel.blood" else df.name
        src = ROOT / source_name
        if not src.exists():
            failures.append(f"desktop/{df.name}: no matching source {source_name}")
            continue
        root_part = src.read_text().split("\npub fn bench_")[0]
        desktop_norm = normalise(df.read_text())
        for item in items(root_part):
            if item not in desktop_norm:
                head = item.splitlines()[0][:90]
                failures.append(f"desktop/{df.name} missing or drifted item: {head}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("desktop kernels match CLI sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
