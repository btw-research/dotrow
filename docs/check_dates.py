# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Compare the bundled dates with a local copy of Rust 1.93.0 RELEASES.md."""

import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path

SHA256 = "184bed0886b85f492a8797b2719089fee2d0765c3fbe8153e09e9e97d1ef8f08"


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected digest for Rust 1.93.0 RELEASES.md")
    tags = re.findall(
        r"^Version (1\.\d+\.\d+) \((20\d\d-\d\d-\d\d)\)",
        raw.decode("utf-8"),
        re.MULTILINE,
    )
    matches = [
        (t, date.fromisoformat(iso)) for t, iso in reversed(tags) if iso < "2026-01-01"
    ]
    matches.sort(key=lambda row: row[1])
    a, b = matches[0][1], matches[-1][1]
    results = {}
    for tag in ("minor", "all"):
        filtered = [e for e in matches if tag == "all" or e[0].endswith(".0")]
        results[f"rust-2015-{tag}"] = {
            "domain": [0, (b - a).days],
            "positions": [(d - a).days for _, d in filtered],
            "labels": [t for t, _ in filtered],
            "dates": [d.isoformat() for _, d in filtered],
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    args = parser.parse_args()
    bundled = Path(__file__).resolve().parents[1] / "examples" / "releases.json"
    if extract(args.notes.read_bytes()) != json.loads(bundled.read_text()):
        raise SystemExit("The extracted dates differ from the bundled dates")
    print("Both series match the pinned release notes.")
