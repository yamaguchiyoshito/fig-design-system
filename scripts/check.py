#!/usr/bin/env python3
"""Check references, version consistency, normative IDs and design token contrast."""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from figlib import VERSION, load_figure, validate_figure
from figlib.render import load_tokens


def md_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md") if not any(x in {".git", ".venv", "dist", "build", "site", "__pycache__"} for x in p.relative_to(ROOT).parts))


def check_markdown() -> list[str]:
    errors = []
    for path in md_files():
        text = path.read_text()
        text = re.sub(r"^```[^\n]*\n.*?^```\s*$", "", text, flags=re.M | re.S)
        for target in re.findall(r"!?\[[^\]]*\]\(([^\s)]+)\)", text):
            parts = urlsplit(target)
            if parts.scheme or not parts.path:
                continue
            actual = (path.parent / unquote(parts.path)).resolve()
            if not actual.is_relative_to(ROOT) or not actual.exists():
                errors.append(f"Broken local link: {path.relative_to(ROOT)} -> {target}")
    return errors


def luminance(color: str) -> float:
    values = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
    return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def check_tokens() -> list[str]:
    errors = []
    tokens = json.loads((ROOT / "tokens/design-tokens.json").read_text())
    for profile in tokens["profiles"]:
        values = load_tokens(profile)
        colors = values["colors"]
        for name, color in colors.items():
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
                errors.append(f"Invalid color: {profile}.{name}")
        for fg in ("ink", "muted", "primary", "secondary", "accent", "danger"):
            for bg in ("background", "node_fill", "group_fill"):
                pair = sorted([luminance(colors[fg]), luminance(colors[bg])])
                contrast = (pair[1] + 0.05) / (pair[0] + 0.05)
                if contrast < 4.5:
                    errors.append(f"Text contrast <4.5: {profile} {fg}/{bg} = {contrast:.2f}")
        for group in ("typography", "spacing", "geometry"):
            for name, value in values[group].items():
                if name != "font_family" and (not isinstance(value, (int, float)) or value <= 0):
                    errors.append(f"Non-positive token: {profile}.{group}.{name}")
    return errors


def check_specs() -> list[str]:
    errors = []
    expected = (ROOT / "VERSION").read_text().strip()
    schema = json.loads((ROOT / "schema/fig.schema.json").read_text())
    tokens = json.loads((ROOT / "tokens/design-tokens.json").read_text())
    if expected != VERSION or expected != tokens["version"] or expected != schema["properties"]["spec_version"]["const"]:
        errors.append("Version mismatch: VERSION, figlib, schema or tokens")
    ids = {}
    for folder in ("spec", "patterns", "docs"):
        for path in (ROOT / folder).glob("*.md"):
            for key in re.findall(r"^#{1,6}\s+([A-Z]{2,4}-\d{3})\b", path.read_text(), re.M):
                if key in ids:
                    errors.append(f"Duplicate normative ID: {key} in {path.relative_to(ROOT)} and {ids[key]}")
                ids[key] = str(path.relative_to(ROOT))
    if len(ids) < 30:
        errors.append("Expected at least 30 identifiable normative rules and pattern decisions")
    for path in sorted((ROOT / "examples").rglob("*.fig.*")):
        if path.suffix not in {".json", ".yaml", ".yml"}:
            continue
        try:
            errors.extend(f"{path.relative_to(ROOT)}: {i.code} {i.message}" for i in validate_figure(load_figure(path)))
        except ValueError as exc:
            errors.append(str(exc))
    print(f"Normative rule / decision IDs: {len(ids)}")
    return errors


class SiteLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()
        self.duplicate_ids = []

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        for key in ("href", "src"):
            if values.get(key):
                self.targets.append(values[key])
        if values.get("id"):
            if values["id"] in self.ids:
                self.duplicate_ids.append(values["id"])
            self.ids.add(values["id"])


def check_site() -> list[str]:
    errors = []
    site = ROOT / "site"
    if not (site / "index.html").is_file():
        return ["Site missing; run python3 scripts/build.py --all first"]
    for path in site.rglob("*.html"):
        parser = SiteLinks()
        parser.feed(path.read_text())
        for name in parser.duplicate_ids:
            errors.append(f"Duplicate HTML ID: {path.relative_to(site)} #{name}")
        for target in parser.targets:
            parts = urlsplit(target)
            if parts.scheme or target.startswith("//"):
                continue
            actual = (path.parent / unquote(parts.path)).resolve() if parts.path else path.resolve()
            if not actual.is_relative_to(site.resolve()) or not actual.exists():
                errors.append(f"Broken site link: {path.relative_to(site)} -> {target}")
            elif parts.fragment and actual.suffix == ".html":
                destination = SiteLinks()
                destination.feed(actual.read_text())
                if unquote(parts.fragment) not in destination.ids:
                    errors.append(f"Broken anchor: {path.relative_to(site)} -> {target}")
    for path in site.rglob("*.svg"):
        tree = ET.parse(path).getroot()
        if tree.get("role") != "img" or tree.find("{http://www.w3.org/2000/svg}title") is None:
            errors.append(f"SVG accessibility metadata missing: {path.relative_to(site)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", action="store_true", help="Also check built site links and anchors")
    args = parser.parse_args()
    errors = check_specs() + check_tokens() + check_markdown()
    if args.site:
        errors += check_site()
    if errors:
        for error in errors:
            print("FAIL " + error)
        return 1
    print("PASS: versions, reference links, rule IDs, examples and token contrast" + (", site links" if args.site else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
