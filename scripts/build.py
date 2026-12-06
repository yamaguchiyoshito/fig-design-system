#!/usr/bin/env python3
"""Build examples, an offline documentation site and reproducible reference bundles."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from figlib import FigureError, load_figure, render_mermaid, render_svg, render_table, validate_figure
from figlib.render import GRAPH_PATTERNS

REPO = "https://github.com/yamaguchiyoshito/fig-design-system"
SOURCE_DIRS = ("spec", "patterns", "profiles", "tokens", "schema", "renderers", "examples", "docs", "adapters", "evaluations", "tests/fixtures")
SOURCE_FILES = ("VERSION", "README.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "CHANGELOG.md", "LICENSE", "requirements.txt", "tests/test_fig.py", "tests/test_examples.py")


def version() -> str:
    return (ROOT / "VERSION").read_text().strip()


def write(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def source_files() -> list[Path]:
    result = [ROOT / p for p in SOURCE_FILES if (ROOT / p).is_file()]
    for directory in SOURCE_DIRS:
        result.extend(p for p in (ROOT / directory).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return sorted(set(result))


def build_examples() -> None:
    paths = sorted(p for p in (ROOT / "examples").rglob("*.fig.*") if p.suffix in {".json", ".yaml", ".yml"})
    count = 0
    for path in paths:
        data = load_figure(path)
        errors = validate_figure(data)
        if errors:
            raise FigureError(f"{path}: {errors}")
        base = path.name.split(".fig.")[0]
        write(path.with_name(base + ".table.md"), render_table(data))
        if data["pattern"] in GRAPH_PATTERNS and all(r["type"] != "precedes" for r in data["relations"]):
            write(path.with_name(base + ".svg"), render_svg(data))
            write(path.with_name(base + ".mmd"), render_mermaid(data))
            count += 1
        else:
            for suffix in (".svg", ".mmd"):
                stale = path.with_name(base + suffix)
                if stale.exists():
                    stale.unlink()
    print(f"Examples: {len(paths)} tables, {count} SVGs and {count} Mermaid sources")


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _zip(folder: Path, target: Path) -> None:
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            name = folder.name + "/" + path.relative_to(folder).as_posix()
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def _bundle_links(text: str, source: Path) -> str:
    def replace(match: re.Match) -> str:
        target = match.group(2)
        if urlsplit(target).scheme or target.startswith("#"):
            return match.group(0)
        path, _, fragment = target.partition("#")
        actual = (source.parent / unquote(path)).resolve()
        if not actual.is_relative_to(ROOT):
            return match.group(0)
        url = f"{REPO}/blob/v{version()}/{actual.relative_to(ROOT).as_posix()}"
        if fragment:
            url += "#" + fragment
        return f"{match.group(1)}({url})"
    return re.sub(r"(!?\[[^\]]*\])\(([^\s)]+)\)", replace, text)


def build_bundle() -> None:
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    skill = dist / "fig-create"
    if skill.exists():
        shutil.rmtree(skill)
    skill.mkdir()
    instruction = (ROOT / "skills/fig-create/SKILL.md").read_text()
    instruction = instruction.replace("](../../", "](references/system/")
    write(skill / "SKILL.md", instruction)
    shutil.copytree(ROOT / "skills/fig-create/agents", skill / "agents")
    system = skill / "references/system"
    files = source_files()
    # An installable skill contains one SKILL.md. Keep only operational references;
    # human guidance, repository maintenance and evaluation infrastructure stay upstream.
    skill_dirs = {"spec", "patterns", "profiles", "tokens", "schema", "renderers", "examples"}
    skill_files = [p for p in files if p.relative_to(ROOT).parts[0] in skill_dirs
                   or p.relative_to(ROOT).as_posix() in {"VERSION", "LICENSE", "requirements.txt"}]
    included = set(skill_files)

    def portable_links(text: str, source: Path) -> str:
        def replace(match: re.Match) -> str:
            target = match.group(2)
            parts = urlsplit(target)
            if parts.scheme or not parts.path:
                return match.group(0)
            actual = (source.parent / unquote(parts.path)).resolve()
            if actual.is_dir():
                actual = actual / ("README.md" if (actual / "README.md").exists() else "index.md")
            if actual in included or not actual.is_relative_to(ROOT):
                return match.group(0)
            url = f"{REPO}/blob/v{version()}/{actual.relative_to(ROOT).as_posix()}"
            if parts.fragment:
                url += "#" + parts.fragment
            return f"{match.group(1)}({url})"
        return re.sub(r"(!?\[[^\]]*\])\(([^\s)]+)\)", replace, text)

    for path in skill_files:
        destination = system / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".md":
            write(destination, portable_links(path.read_text(), path))
        else:
            shutil.copy2(path, destination)
    for path in (ROOT / "figlib").glob("*.py"):
        write(system / "figlib" / path.name, path.read_text())
    write(system / "scripts/fig.py", (ROOT / "scripts/fig.py").read_text())
    wrapper = '''#!/usr/bin/env python3
"""Run the bundled FIG CLI without relying on its original repository."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[1] / "references/system/scripts/fig.py"), run_name="__main__")
'''
    write(skill / "scripts/fig.py", wrapper)
    shutil.copy2(ROOT / "LICENSE", skill / "LICENSE")
    source_records = {p.relative_to(ROOT).as_posix(): _hash(p) for p in skill_files}
    source_records["skills/fig-create/SKILL.md"] = _hash(ROOT / "skills/fig-create/SKILL.md")
    for path in sorted((ROOT / "figlib").glob("*.py")):
        source_records[path.relative_to(ROOT).as_posix()] = _hash(path)
    source_records["scripts/fig.py"] = _hash(ROOT / "scripts/fig.py")
    records = {p.relative_to(system).as_posix(): _hash(p) for p in sorted(system.rglob("*")) if p.is_file()}
    manifest = {"spec_version": version(), "canonical_repository": REPO, "ref": "v" + version(),
                "source_digest": hashlib.sha256(json.dumps(source_records, sort_keys=True).encode()).hexdigest(),
                "files": records, "source_files": source_records,
                "notice": "Operational snapshot. Links to excluded human/maintenance documents use tagged upstream URLs. No automatic synchronization."}
    write(skill / "references/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    order = [ROOT / "AGENTS.md"] + [ROOT / "spec" / name for name in (
        "philosophy.md", "semantic-grammar.md", "epistemic-grammar.md", "visual-grammar.md", "composition.md",
        "typography.md", "color.md", "annotation.md", "conformance.md")]
    order += sorted((ROOT / "patterns").glob("*.md")) + sorted((ROOT / "profiles").glob("*.md"))
    order += [ROOT / "docs/getting-started.md", ROOT / "renderers/README.md", ROOT / "docs/compatibility.md"]
    sections = [f"# FIG Design System 参照バンドル\n\nVersion: {version()}\n正本: {REPO}\n\n"
                "以下は同一バージョンの正本から生成した参照資料です。外部URLを開けない場合も必須規則を読めます。\n"]
    for path in order:
        if not path.is_file():
            raise FileNotFoundError(f"Required reference missing: {path.relative_to(ROOT)}")
        sections.append(f"\n---\n\n参照元: `{path.relative_to(ROOT).as_posix()}`\n\n" + _bundle_links(path.read_text(), path))
    sections.append("\n---\n\n# デザイントークン\n\n```json\n" + (ROOT / "tokens/design-tokens.json").read_text() + "```\n")
    sections.append("\n# FIG-IR JSON Schema\n\n```json\n" + (ROOT / "schema/fig.schema.json").read_text() + "```\n")
    write(dist / "fig-reference.md", "\n".join(sections))
    _zip(skill, dist / "fig-create.skill.zip")
    manifest["artifacts"] = {name: _hash(dist / name) for name in ("fig-reference.md", "fig-create.skill.zip")}
    write(dist / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    write(dist / "SHA256SUMS", "".join(f"{_hash(dist / name)}  {name}\n" for name in ("fig-reference.md", "fig-create.skill.zip", "manifest.json")))
    print("Bundle: fig-reference.md, fig-create.skill.zip, manifest.json, SHA256SUMS")


def page_path(source: Path) -> Path:
    rel = source.relative_to(ROOT)
    if rel == Path("README.md"):
        return Path("index.html")
    return rel.with_suffix(".html")


def _site_markdown(text: str, source: Path) -> str:
    # Markdown links are rewritten against the original source directory.
    def replace(match: re.Match) -> str:
        target = match.group(2)
        if urlsplit(target).scheme or target.startswith("#"):
            return match.group(0)
        path, separator, fragment = target.partition("#")
        actual = (source.parent / unquote(path)).resolve()
        if actual.is_dir():
            actual /= "README.md" if (actual / "README.md").exists() else "index.md"
        if actual.is_file() and actual.is_relative_to(ROOT):
            destination = page_path(actual) if actual.suffix == ".md" else actual.relative_to(ROOT)
            relative = os.path.relpath(destination, page_path(source).parent).replace(os.sep, "/")
            return f"{match.group(1)}({relative}{separator}{fragment})"
        return match.group(0)
    return re.sub(r"(!?\[[^\]]*\])\(([^\s)]+)\)", replace, text)


def _title(path: Path) -> str:
    match = re.search(r"^# +(.+)$", path.read_text(), re.M)
    return match.group(1).strip() if match else path.stem


def build_site() -> None:
    if not shutil.which("pandoc"):
        raise RuntimeError("Pandoc is required: install pandoc, then rerun --site.")
    site = ROOT / "site"
    if site.exists():
        shutil.rmtree(site)
    site.mkdir()
    files = source_files() + [ROOT / "skills/fig-create/SKILL.md"]
    pages = [p for p in files if p.suffix == ".md"]
    navigation = [("はじめる", ["README.md", "docs/getting-started.md", "docs/visual-dictionary.md", "AGENTS.md"]),
                  ("規格を読む", ["spec/semantic-grammar.md", "spec/epistemic-grammar.md", "spec/visual-grammar.md", "spec/conformance.md"]),
                  ("制作する", ["patterns/index.md", "examples/README.md", "adapters/README.md", "renderers/README.md"]),
                  ("維持する", ["docs/verification.md", "evaluations/README.md", "docs/governance.md", "CHANGELOG.md", "CONTRIBUTING.md"])]
    search = []
    for path in pages:
        output = site / page_path(path)
        prefix = os.path.relpath(site, output.parent).replace(os.sep, "/")
        text = path.read_text()
        converted = subprocess.run(["pandoc", "--from=gfm", "--to=html5", "--wrap=none"],
                                   input=_site_markdown(text, path), capture_output=True, text=True, check=True).stdout
        converted = re.sub(r'<p>(<img\b[^>]+>)</p>', r'<div class="diagram-scroll" tabindex="0" aria-label="図。横方向へスクロールできます">\1</div>', converted)
        title = _title(path)
        nav = []
        for name, items in navigation:
            links = []
            for rel in items:
                p = ROOT / rel
                if p.is_file():
                    active = ' aria-current="page"' if p == path else ""
                    href = f"{prefix}/{page_path(p).as_posix()}"
                    links.append(f'<a href="{html.escape(href)}"{active}>{html.escape(_title(p))}</a>')
            nav.append(f'<div class="nav-group"><p>{name}</p>{"".join(links)}</div>')
        landing = ""
        if path == ROOT / "README.md":
            landing = f'''<section class="hero"><div class="eyebrow">A SHARED LANGUAGE FOR KNOWLEDGE · V{version()}</div>
<h1>知識を、<br><span>意味を保った図へ。</span></h1><p>読む人にも、つくるAIにも。同じ意味文法から始める、図解の共通基盤。</p>
<div class="hero-actions"><a class="primary" href="docs/getting-started.html">作例から始める <span aria-hidden="true">↗</span></a><a href="AGENTS.html">AIの参照入口 <span aria-hidden="true">→</span></a></div>
<div class="hero-figure" tabindex="0" aria-label="図。横方向へスクロールできます"><img src="examples/04-hypothesis-link/example.svg" alt="観測された二つの出来事を、未確認の仮説としての因果線で結ぶ図"/><p>FIG.04　観測と仮説を分け、関係の確かさを描く。</p></div></section>'''
        doc = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="AIと人間で共有する図解の意味文法、制作手順、作例、検査。"><title>{html.escape(title)} | FIG Design System</title>
<link rel="stylesheet" href="{prefix}/assets/style.css"></head><body>
<a class="skip-link" href="#content">本文へ移動</a><header class="top"><a class="brand" href="{prefix}/index.html"><span class="brand-mark" aria-hidden="true">● ● ●<br>● ● ●</span><span>FIG <small>DESIGN SYSTEM</small></span></a>
<div class="top-right"><span class="version">v{version()}</span><a href="{REPO}">GitHub ↗</a></div></header>
<div class="layout"><aside><details class="nav-shell" open><summary>参照ドキュメント</summary><label for="search">文書を検索</label><input id="search" type="search" placeholder="因果、根拠、SVG…" autocomplete="off"><div id="search-results" aria-live="polite"></div><nav aria-label="ドキュメント">{"".join(nav)}</nav></details></aside>
<main id="content">{landing}<article>{converted}</article><footer><span>FIG Design System · v{version()} · MIT</span><a href="{REPO}/blob/main/{path.relative_to(ROOT).as_posix()}">正本のMarkdownを見る ↗</a></footer></main></div>
<script src="{prefix}/assets/search-data.js"></script><script src="{prefix}/assets/search.js" data-root="{prefix}/" defer></script></body></html>'''
        write(output, doc)
        plain = re.sub(r"[#*`|\[\]()]", " ", text)
        search.append({"title": title, "path": page_path(path).as_posix(), "text": " ".join(plain.split())[:9000]})
    for path in files:
        if path.suffix != ".md":
            dest = site / path.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    shutil.copytree(ROOT / "web/assets", site / "assets", dirs_exist_ok=True)
    write(site / "assets/search-data.js", "window.FIG_SEARCH=" + json.dumps(search, ensure_ascii=False).replace("</", "<\\/") + ";\n")
    write(site / ".nojekyll", "")
    print(f"Site: {len(pages)} HTML pages, offline search, local assets")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--bundle", action="store_true")
    parser.add_argument("--site", action="store_true")
    args = parser.parse_args()
    if not any(vars(args).values()):
        parser.print_help()
        return 0
    try:
        if args.all or args.examples:
            build_examples()
        if args.all or args.bundle:
            build_bundle()
        if args.all or args.site:
            build_site()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
