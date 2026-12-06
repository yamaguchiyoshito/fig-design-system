#!/usr/bin/env python3
"""Verify manifest hashes and execute the packaged skill outside its repository."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    dist = ROOT / "dist"
    manifest = json.loads((dist / "manifest.json").read_text())
    for name, expected in manifest["artifacts"].items():
        if digest(dist / name) != expected:
            raise ValueError(f"Artifact mismatch: {name}")
    for line in (dist / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if digest(dist / name) != expected:
            raise ValueError(f"Checksum mismatch: {name}")
    with tempfile.TemporaryDirectory(prefix="fig-portability-") as temporary:
        work = Path(temporary)
        with zipfile.ZipFile(dist / "fig-create.skill.zip") as archive:
            for name in archive.namelist():
                if not (work / name).resolve().is_relative_to(work):
                    raise ValueError("Unsafe archive member")
            archive.extractall(work)
        skill = work / "fig-create"
        if list(skill.rglob("SKILL.md")) != [skill / "SKILL.md"]:
            raise ValueError("A portable skill must contain exactly one SKILL.md")
        system = skill / "references/system"
        inner = json.loads((skill / "references/manifest.json").read_text())
        if inner["source_digest"] != manifest["source_digest"]:
            raise ValueError("Source digest differs between manifests")
        for path, expected in inner["files"].items():
            if digest(system / path) != expected:
                raise ValueError(f"Snapshot mismatch: {path}")
        for path in skill.rglob("*.md"):
            text = re.sub(r"^```[^\n]*\n.*?^```\s*$", "", path.read_text(), flags=re.M | re.S)
            for target in re.findall(r"!?\[[^\]]*\]\(([^\s)]+)\)", text):
                parts = urlsplit(target)
                if parts.scheme or not parts.path:
                    continue
                actual = (path.parent / unquote(parts.path)).resolve()
                if not actual.is_relative_to(skill) or not actual.exists():
                    raise ValueError(f"Broken portable reference: {path.relative_to(skill)} -> {target}")
        command = [sys.executable, str(skill / "scripts/fig.py")]
        result = subprocess.run(command + ["validate", "--json"], cwd=work, capture_output=True, text=True, check=True)
        records = json.loads(result.stdout)
        if not records or not all(record["valid"] for record in records):
            raise ValueError("Packaged example validation failed")
        example = system / "examples/04-hypothesis-link/example.fig.json"
        output = work / "portable.svg"
        subprocess.run(command + ["render", str(example), "--format", "svg", "--output", str(output)],
                       cwd=work, capture_output=True, text=True, check=True)
        if not output.is_file() or "仮説" not in output.read_text():
            raise ValueError("Packaged render lost the hypothesis label")
    print(f"PASS: artifact hashes, {len(inner['files'])} snapshot files, portable links, {len(records)} examples and SVG generation outside repository")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        print(f"BUNDLE FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
