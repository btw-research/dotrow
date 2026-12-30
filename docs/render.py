# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Make a single offline page from the library, chart and Rust dates."""

import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    src = (HERE.parent / "src" / "rails.mjs").read_text(encoding="utf-8")
    code = src.replace("export function rails(", "function rails(")
    data = json.loads((HERE.parent / "examples" / "releases.json").read_text(encoding="utf-8"))
    for row in data.values():
        if not all(re.fullmatch(r"1\.\d+\.\d+", tag) for tag in row["labels"]):
            raise ValueError("Expected numeric Rust version labels")
    payload = json.dumps(data, separators=(",", ":")).replace("<", r"\u003c")
    page = (
        (HERE / "page.in")
        .read_text(encoding="utf-8")
        .replace("/* MODULES */\n", code)
        .replace("/* DATA */", payload)
        .replace("/* CHART */\n", (HERE / "chart.js").read_text(encoding="utf-8"))
    )
    for name in ("script", "style"):
        content, = re.findall(f"<{name}>(.*?)</{name}>", page, flags=re.S)
        digest = hashlib.sha256(content.encode("utf-8")).digest()
        page = page.replace(f"__{name.upper()}__", base64.b64encode(digest).decode("ascii"))
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without writing")
    args = parser.parse_args()
    dest = HERE / "index.html"
    if args.check:
        if dest.read_text(encoding="utf-8") != render():
            raise SystemExit("Page needs regeneration")
        print("Standalone page matches the library and pinned event dates.")
    else:
        dest.write_text(render(), encoding="utf-8")
