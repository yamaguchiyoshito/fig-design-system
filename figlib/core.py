"""Strict local-only FIG input and validation. No reference URL is fetched."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT_BYTES = 2 * 1024 * 1024


class FigureError(ValueError):
    """An actionable parsing, validation, or rendering failure."""


@dataclass(frozen=True)
class Issue:
    code: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def _yaml_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    result = {}
    for key_node, value_node in node.value:
        if key_node.tag == "tag:yaml.org,2002:merge":
            raise FigureError("V-PARSE-001: YAML merge keys are not supported; write fields explicitly.")
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise FigureError("V-PARSE-001: Object keys must be strings.")
        if key in result:
            raise FigureError(f"V-PARSE-001: Duplicate YAML key: {key!r}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _yaml_mapping)


def _json_mapping(pairs: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise FigureError(f"V-PARSE-001: Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _nonfinite(value: str) -> None:
    raise FigureError(f"V-PARSE-001: Non-finite number is forbidden: {value}")


def load_figure(path: str | Path) -> dict:
    """Read UTF-8 JSON or YAML, rejecting aliases, duplicate keys and NaN."""
    path = Path(path)
    try:
        if path.stat().st_size > MAX_INPUT_BYTES:
            raise FigureError("V-PARSE-001: Input exceeds the 2 MiB limit; split the figure.")
        raw = path.read_text(encoding="utf-8")
        if path.suffix.lower() == ".json":
            data = json.loads(raw, object_pairs_hook=_json_mapping, parse_constant=_nonfinite)
        elif path.suffix.lower() in {".yaml", ".yml"}:
            if any(isinstance(event, yaml.AliasEvent) for event in yaml.parse(raw)):
                raise FigureError("V-PARSE-001: YAML aliases are forbidden; write each value explicitly.")
            data = yaml.load(raw, Loader=UniqueKeyLoader)
        else:
            raise FigureError("V-PARSE-001: Use a .json, .yaml or .yml file.")
    except (OSError, UnicodeError, yaml.YAMLError, json.JSONDecodeError, RecursionError) as exc:
        raise FigureError(f"V-PARSE-001: Cannot read {path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise FigureError("V-PARSE-001: The figure root must be an object.")
    _walk_input(data)
    return data


def _walk_input(value: Any, depth: int = 0) -> None:
    if depth > 64:
        raise FigureError("V-PARSE-001: Input nesting exceeds 64 levels.")
    if isinstance(value, float) and not math.isfinite(value):
        raise FigureError("V-PARSE-001: NaN and infinity are forbidden.")
    if isinstance(value, str):
        for char in value:
            point = ord(char)
            if not (point in {9, 10, 13} or 0x20 <= point <= 0xD7FF or
                    0xE000 <= point <= 0xFFFD or 0x10000 <= point <= 0x10FFFF):
                raise FigureError("V-PARSE-001: Text contains an invalid XML/Unicode character.")
    elif isinstance(value, dict):
        for key, child in value.items():
            _walk_input(key, depth + 1)
            _walk_input(child, depth + 1)
    elif isinstance(value, list):
        for child in value:
            _walk_input(child, depth + 1)


def validate_figure(data: Any, schema_path: str | Path | None = None) -> list[Issue]:
    """Check structure and references, not the truth of claims or cited sources."""
    issues: list[Issue] = []
    try:
        _walk_input(data)
    except FigureError as exc:
        return [Issue("V-PARSE-001", "$", str(exc))]
    schema = json.loads(Path(schema_path or ROOT / "schema/fig.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for error in sorted(validator.iter_errors(data), key=lambda item: str(list(item.absolute_path))):
        path = "$" + "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in error.absolute_path)
        issues.append(Issue("V-SCH-001", path, error.message))
    if issues:
        return issues

    indexes = {}
    for collection in ("nodes", "relations", "groups", "sources"):
        index = {}
        for i, item in enumerate(data.get(collection, [])):
            if item["id"] in index:
                issues.append(Issue("V-ID-001", f"$.{collection}[{i}].id", f"Duplicate {collection} ID: {item['id']}"))
            index[item["id"]] = item
        indexes[collection] = index

    nodes, groups, sources = indexes["nodes"], indexes["groups"], indexes["sources"]
    for i, node in enumerate(data["nodes"]):
        if "group" in node and node["group"] not in groups:
            issues.append(Issue("V-REF-002", f"$.nodes[{i}].group", f"Unknown group: {node['group']}"))
    for i, relation in enumerate(data["relations"]):
        for side in ("source", "target"):
            if relation[side] not in nodes:
                issues.append(Issue("V-REF-001", f"$.relations[{i}].{side}", f"Unknown node: {relation[side]}"))
    for i, group in enumerate(data.get("groups", [])):
        if "parent" in group and group["parent"] not in groups:
            issues.append(Issue("V-REF-002", f"$.groups[{i}].parent", f"Unknown parent group: {group['parent']}"))
        visited = set()
        current = group["id"]
        while current in groups:
            if current in visited:
                issues.append(Issue("V-SEM-004", f"$.groups[{i}]", f"Group inclusion cycle at {current}"))
                break
            visited.add(current)
            current = groups[current].get("parent")

    def check_epistemic(ep: dict, path: str) -> None:
        if ep["status"] in {"supported", "contested"} and not ep["sources"]:
            issues.append(Issue("V-EPI-001", path + ".sources", "Supported/contested claims require at least one source ID."))
        for source in ep["sources"]:
            if source not in sources:
                issues.append(Issue("V-EPI-002", path + ".sources", f"Unknown source: {source}"))
        if ep["status"] == "not_applicable" and ep["claim"] != "definition":
            issues.append(Issue("V-EPI-003", path + ".status", "not_applicable is reserved for definitions/model assumptions."))

    check_epistemic(data["epistemic"], "$.epistemic")
    for collection in ("nodes", "relations"):
        for i, item in enumerate(data[collection]):
            if "epistemic" in item:
                check_epistemic(item["epistemic"], f"$.{collection}[{i}].epistemic")
    for i, relation in enumerate(data["relations"]):
        if relation["type"] != "causes":
            continue
        ep = relation.get("epistemic", data["epistemic"])
        supported = ep["status"] in {"supported", "contested"} and bool(ep["sources"])
        hypothesis = ep["claim"] == "hypothesis" and ep["status"] == "unverified"
        model_definition = (ep["claim"] == "definition" and ep["status"] == "not_applicable" and
                            data["representation"] == "conceptual")
        if not (supported or hypothesis or model_definition):
            issues.append(Issue("V-EPI-004", f"$.relations[{i}].epistemic",
                                "Causal claims require sources, explicit unverified hypothesis, or conceptual model definition."))
    return issues


def require_valid(data: dict) -> None:
    issues = validate_figure(data)
    if issues:
        raise FigureError("\n".join(f"{issue.code} {issue.path}: {issue.message}" for issue in issues))
