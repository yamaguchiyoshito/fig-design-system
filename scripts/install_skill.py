#!/usr/bin/env python3
"""Install the built portable skill into an explicitly selected directory."""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="Agent skills directory, not the final fig-create directory")
    args = parser.parse_args()
    source = ROOT / "dist/fig-create"
    target = args.target.expanduser().resolve() / "fig-create"
    if not (source / "SKILL.md").is_file():
        parser.error("Run python3 scripts/build.py --bundle first.")
    if target.exists():
        parser.error(f"Existing skill preserved; destination already exists: {target}")
    if target.is_relative_to(source.resolve()):
        parser.error("Destination cannot be inside the source bundle.")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"Installed {target}. Confirm discovery in your agent host; no settings files were overwritten.")


if __name__ == "__main__":
    main()
