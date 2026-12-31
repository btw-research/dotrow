# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Build and check every named public lemma on the audit list."""

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
source = (HERE / "Audit.lean").read_text()
expected = re.findall(r"^#print axioms (\S+)$", source, re.MULTILINE)
declared = re.findall(
    r"^theorem (\w+)", (HERE / "Rails.lean").read_text(), re.MULTILINE
)
if expected != ["DotRow.Rails." + name for name in declared]:
    raise ValueError("The theorem list in Audit.lean differs from Rails.lean")
if len(expected) != len(set(expected)) or len(expected) != 22:
    raise ValueError("Expected 22 distinct declarations")
subprocess.run(["lake", "build"], cwd=HERE, check=True)
logs = subprocess.check_output(
    ["lake", "env", "lean", "Audit.lean"], cwd=HERE, text=True
)
print(logs, end="")
found = []
for s in logs.splitlines():
    m = re.fullmatch(
        r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",
        s,
    )
    if not m or (m[2] and not set(m[2].split(", ")) <= ALLOWED):
        raise ValueError(s)
    found.append(m[1])
if found != expected:
    raise ValueError("Incomplete declaration check")
print(f"Verified {len(found)} declarations")
