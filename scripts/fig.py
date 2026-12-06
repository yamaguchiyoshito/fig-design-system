#!/usr/bin/env python3
"""FIG CLI: strict validation and accessible local exports."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from figlib import FigureError, load_figure, render_mermaid, render_svg, render_table, validate_figure


def _inputs(paths: list[str]) -> list[Path]:
    result = []
    for value in paths or [str(ROOT / "examples")]:
        path = Path(value)
        if path.is_dir():
            result.extend(file for file in path.rglob("*.fig.*") if file.suffix in {".json", ".yaml", ".yml"})
        else:
            result.append(path)
    return sorted(set(result))


def _write(path: str, value: str) -> None:
    if path == "-":
        print(value, end="")
        return
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=output.parent, prefix=".fig-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(value)
        os.replace(temporary, output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FIG-IR 0.1.0 の検査と描画")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="構文・意味参照を検査する。事実の真偽は保証しない。")
    validate.add_argument("files", nargs="*")
    validate.add_argument("--json", action="store_true", help="機械可読の検査結果")
    render = commands.add_parser("render", help="意味を明示した図/関係表を生成する")
    render.add_argument("input")
    render.add_argument("--format", choices=["svg", "mermaid", "table"], required=True)
    render.add_argument("--output", required=True, help="出力ファイル。- は標準出力。")
    render.add_argument("--profile", choices=["default", "editorial", "presentation", "vivia", "inline-chat"])
    args = parser.parse_args(argv)
    if args.command == "validate":
        paths = _inputs(args.files)
        if not paths:
            print("V-PARSE-001: No FIG inputs found.", file=sys.stderr)
            return 1
        report = []
        for path in paths:
            try:
                issues = [item.to_dict() for item in validate_figure(load_figure(path))]
            except (FigureError, OSError, ValueError) as exc:
                issues = [{"code": "V-PARSE-001", "path": "$", "message": str(exc)}]
            report.append({"path": str(path), "valid": not issues, "issues": issues})
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            for result in report:
                print(("PASS " if result["valid"] else "FAIL ") + result["path"])
                for issue in result["issues"]:
                    print(f"  {issue['code']} {issue['path']}: {issue['message']}")
            print(f"{sum(item['valid'] for item in report)}/{len(report)} valid; factual truth is not checked.")
        return 0 if all(item["valid"] for item in report) else 1
    try:
        data = load_figure(args.input)
        if args.profile:
            data["profile"] = args.profile
        value = (render_svg(data) if args.format == "svg" else
                 render_mermaid(data) if args.format == "mermaid" else render_table(data))
        _write(args.output, value)
    except (FigureError, OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
